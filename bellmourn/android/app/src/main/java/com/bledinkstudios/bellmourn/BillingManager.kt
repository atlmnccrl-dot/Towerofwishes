package com.bledinkstudios.bellmourn

import android.os.Handler
import android.os.Looper
import com.android.billingclient.api.AcknowledgePurchaseParams
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.ConsumeParams
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.ProductDetails
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryPurchasesParams
import org.json.JSONArray
import org.json.JSONObject

/**
 * Google Play Billing (Play Billing Library 9.1). One-time products only (no subscriptions).
 * - Products and their localised prices come from Google Play (queryProductDetailsAsync).
 * - A purchase is reported to the game only once Google Play says PURCHASED and its signature checks out against the
 *   licensing key (when one is configured; see Security.kt). PENDING purchases are reported as pending and grant
 *   nothing until they complete. Permanent products are acknowledged (within Google's 3-day window, or Google refunds
 *   them); consumable ids (none are sold yet) would be consumed.
 * - restore() asks Google Play for everything the account owns: the game replaces its list with the answer, so a
 *   refunded or revoked purchase disappears on the next launch or return to the app.
 */
class BillingManager(private val activity: MainActivity, private val bridge: NativeBridge) : PurchasesUpdatedListener {
    private val main = Handler(Looper.getMainLooper())
    private val details = mutableMapOf<String, ProductDetails>()
    private var consumables: Set<String> = emptySet() // product ids sold as consumables (none in the current catalog)
    private val client: BillingClient = BillingClient.newBuilder(activity)
        .setListener(this)
        .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
        .enableAutoServiceReconnection()
        .build()
    private var connected = false
    private var connecting = false
    private val waiting = mutableListOf<() -> Unit>()

    /** Connect once; calls made while connecting wait for it (and run, connected or not: their own call then reports why). */
    fun connect(then: (() -> Unit)? = null) {
        if (connected) { then?.invoke(); return }
        then?.let { waiting.add(it) }
        if (connecting) return
        connecting = true
        client.startConnection(object : BillingClientStateListener {
            override fun onBillingSetupFinished(billingResult: BillingResult) {
                main.post {
                    connecting = false; connected = billingResult.responseCode == BillingClient.BillingResponseCode.OK
                    val run = waiting.toList(); waiting.clear(); run.forEach { it() }
                }
            }
            override fun onBillingServiceDisconnected() { main.post { connected = false; connecting = false } } // the library reconnects on the next call
        })
    }

    fun products(ids: List<String>, ok: (JSONObject) -> Unit, fail: (String, String) -> Unit) {
        if (ids.isEmpty()) { ok(JSONObject().put("products", JSONArray()).put("unfetched", JSONArray())); return }
        connect {
            val q = QueryProductDetailsParams.newBuilder().setProductList(ids.map {
                QueryProductDetailsParams.Product.newBuilder().setProductId(it).setProductType(BillingClient.ProductType.INAPP).build()
            }).build()
            client.queryProductDetailsAsync(q) { result, res ->
                main.post {
                    if (result.responseCode != BillingClient.BillingResponseCode.OK) { fail(code(result.responseCode), result.debugMessage); return@post }
                    val out = JSONArray()
                    for (pd in res.productDetailsList) {
                        details[pd.productId] = pd
                        val offer = pd.oneTimePurchaseOfferDetailsList?.firstOrNull() ?: pd.oneTimePurchaseOfferDetails
                        out.put(JSONObject().put("id", pd.productId).put("title", pd.name)
                            .put("price", offer?.formattedPrice ?: "").put("micros", offer?.priceAmountMicros ?: 0).put("currency", offer?.priceCurrencyCode ?: ""))
                    }
                    val missing = JSONArray(); for (u in res.unfetchedProductList) missing.put(u.productId)
                    ok(JSONObject().put("products", out).put("unfetched", missing))
                }
            }
        }
    }

    fun buy(productId: String, launched: () -> Unit, fail: (String, String) -> Unit) {
        val pd = details[productId] ?: run { fail("unknown-product", "$productId has not been loaded from Google Play"); return }
        connect {
            val offer = pd.oneTimePurchaseOfferDetailsList?.firstOrNull()
            val p = BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(pd)
            offer?.offerToken?.let { p.setOfferToken(it) }
            val r = client.launchBillingFlow(activity, BillingFlowParams.newBuilder().setProductDetailsParamsList(listOf(p.build())).build())
            if (r.responseCode == BillingClient.BillingResponseCode.OK) launched() else fail(code(r.responseCode), r.debugMessage)
        }
    }

    /** Everything the Google account owns in this app (also used after a reinstall or on a new device). */
    fun restore(ok: (JSONObject) -> Unit, fail: (String, String) -> Unit) {
        connect {
            client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build()) { result, purchases ->
                main.post {
                    if (result.responseCode != BillingClient.BillingResponseCode.OK) { fail(code(result.responseCode), result.debugMessage); return@post }
                    val list = JSONArray(); for (p in purchases) process(p)?.let { list.put(it) }
                    ok(JSONObject().put("purchases", list))
                }
            }
        }
    }

    override fun onPurchasesUpdated(billingResult: BillingResult, purchases: MutableList<Purchase>?) {
        main.post {
            when (billingResult.responseCode) {
                BillingClient.BillingResponseCode.OK -> {
                    val list = JSONArray(); for (p in purchases ?: emptyList()) process(p)?.let { list.put(it) }
                    bridge.emit("purchases", JSONObject().put("purchases", list).put("complete", false))
                }
                BillingClient.BillingResponseCode.USER_CANCELED -> bridge.emit("purchase", JSONObject().put("status", "canceled"))
                BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED -> restore({ d -> bridge.emit("purchases", d.put("complete", true)); bridge.emit("purchase", JSONObject().put("status", "owned")) }, { _, _ -> })
                else -> bridge.emit("purchase", JSONObject().put("status", "error").put("code", code(billingResult.responseCode)).put("message", billingResult.debugMessage))
            }
        }
    }

    /** One purchase: checked, acknowledged (or consumed), described for the game; null when it must not count. */
    private fun process(p: Purchase): JSONObject? {
        val products = JSONArray(); p.products.forEach { products.put(it) }
        return when (p.purchaseState) {
            Purchase.PurchaseState.PURCHASED -> {
                val verified = Security.verify(BuildConfig.PLAY_LICENSE_KEY, p.originalJson, p.signature)
                if (verified == false) { bridge.emit("purchase", JSONObject().put("status", "error").put("code", "verification-failed").put("message", "signature check failed")); return null }
                if (p.products.any { it in consumables }) {
                    client.consumeAsync(ConsumeParams.newBuilder().setPurchaseToken(p.purchaseToken).build()) { _, _ -> }
                } else if (!p.isAcknowledged) {
                    client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.purchaseToken).build()) { r ->
                        // not acknowledged (offline): the next restore (every launch and resume) tries again, well inside the 3 days
                        if (r.responseCode != BillingClient.BillingResponseCode.OK) bridge.emit("purchase", JSONObject().put("status", "note").put("code", "ack-" + code(r.responseCode)))
                    }
                }
                JSONObject().put("products", products).put("state", "purchased").put("verified", verified == true).put("acknowledged", p.isAcknowledged)
            }
            Purchase.PurchaseState.PENDING -> JSONObject().put("products", products).put("state", "pending")
            else -> null
        }
    }

    fun end() { client.endConnection() }

    private fun code(c: Int) = when (c) {
        BillingClient.BillingResponseCode.SERVICE_UNAVAILABLE -> "service-unavailable"
        BillingClient.BillingResponseCode.BILLING_UNAVAILABLE -> "billing-unavailable"
        BillingClient.BillingResponseCode.ITEM_UNAVAILABLE -> "item-unavailable"
        BillingClient.BillingResponseCode.DEVELOPER_ERROR -> "developer-error"
        BillingClient.BillingResponseCode.NETWORK_ERROR -> "network-error"
        BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED -> "already-owned"
        BillingClient.BillingResponseCode.USER_CANCELED -> "canceled"
        BillingClient.BillingResponseCode.SERVICE_DISCONNECTED -> "disconnected"
        else -> "error-$c"
    }
}
