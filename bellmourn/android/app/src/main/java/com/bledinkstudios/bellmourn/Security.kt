package com.bledinkstudios.bellmourn

import android.util.Base64
import java.security.KeyFactory
import java.security.Signature
import java.security.spec.X509EncodedKeySpec

/**
 * Checks a Google Play purchase's signature with the app's licensing public key (Play Console > Monetization setup).
 * This guards against a tampered purchase on this device. A server check (Google Play Developer API,
 * purchases.products.get) is stronger and is the recommended next step once Bellmourn has a backend.
 */
object Security {
    /** true: genuine; false: forged or malformed; null: no key configured (the purchase cannot be checked here). */
    fun verify(base64PublicKey: String, signedData: String, signature: String): Boolean? {
        if (base64PublicKey.isBlank()) return null
        if (signedData.isEmpty() || signature.isEmpty()) return false
        return try {
            val key = KeyFactory.getInstance("RSA").generatePublic(X509EncodedKeySpec(Base64.decode(base64PublicKey, Base64.DEFAULT)))
            val sig = Signature.getInstance("SHA1withRSA")
            sig.initVerify(key)
            sig.update(signedData.toByteArray(Charsets.UTF_8))
            sig.verify(Base64.decode(signature, Base64.DEFAULT))
        } catch (e: Exception) {
            false
        }
    }
}
