// Written by tools/v25-fixtures.mjs with version 25's own code. Do not edit by hand, and do not regenerate with a later build.
export default {
 "fresh": {
  "meta": {
   "v": 3,
   "unlocked": [
    "warden",
    "huntress",
    "bellbreaker"
   ],
   "mastery": {},
   "shards": 0,
   "tower": {},
   "challenges": {},
   "done": [],
   "codex": {
    "foes": {},
    "bosses": {},
    "boons": {},
    "echoes": {},
    "lore": {},
    "endings": []
   },
   "friends": [],
   "quests": {},
   "hints": {},
   "runs": 0,
   "best": {
    "act": 0,
    "depth": 0
   },
   "story": {
    "seen": {}
   },
   "settings": {},
   "tolls": {
    "max": 0,
    "clear": -1
   },
   "toll": 0
  },
  "run": null
 },
 "city-in-progress": {
  "meta": {
   "v": 3,
   "unlocked": [
    "warden",
    "huntress",
    "bellbreaker"
   ],
   "mastery": {},
   "shards": 0,
   "tower": {},
   "challenges": {},
   "done": [],
   "codex": {
    "foes": {},
    "bosses": {},
    "boons": {},
    "echoes": {},
    "lore": {},
    "endings": []
   },
   "friends": [],
   "quests": {},
   "hints": {},
   "runs": 0,
   "best": {
    "act": 0,
    "depth": 0
   },
   "story": {
    "seen": {
     "tutorial": true,
     "crow": true,
     "opening": true
    }
   },
   "settings": {},
   "tolls": {
    "max": 0,
    "clear": -1
   },
   "toll": 0
  },
  "run": {
   "v": 3,
   "seed": 101,
   "hero": "warden",
   "act": 1,
   "map": {
    "act": 1,
    "nodes": [
     {
      "id": "1-0-0",
      "kind": "area",
      "act": 1,
      "row": 0,
      "x": 0.5,
      "y": 0,
      "next": [
       "1-1-0",
       "1-1-1",
       "1-1-2"
      ],
      "area": "gate",
      "tier": 0,
      "boss": "gaoler",
      "label": "GALLOWS GATE",
      "icon": "area",
      "variant": "gate.bloodmoon",
      "condition": "bloodmoon",
      "cond": "THE GALLOWS MOON"
     },
     {
      "id": "1-1-0",
      "kind": "event",
      "act": 1,
      "row": 1,
      "x": 0.209,
      "y": 0.125,
      "next": [
       "1-2-0"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "1-1-1",
      "kind": "event",
      "act": 1,
      "row": 1,
      "x": 0.522,
      "y": 0.125,
      "next": [
       "1-2-0",
       "1-2-1"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "1-1-2",
      "kind": "trial",
      "act": 1,
      "row": 1,
      "x": 0.836,
      "y": 0.125,
      "next": [
       "1-2-1"
      ],
      "label": "TRIAL",
      "icon": "trial",
      "area": "undercroft",
      "tier": 2
     },
     {
      "id": "1-2-0",
      "kind": "area",
      "act": 1,
      "row": 2,
      "x": 0.189,
      "y": 0.25,
      "next": [
       "1-3-0"
      ],
      "area": "foundry",
      "tier": 1.5,
      "boss": "founder",
      "label": "THE BELL FOUNDRY",
      "icon": "area",
      "variant": "foundry.storm",
      "condition": "storm",
      "cond": "LIGHTNING ON THE GANTRY"
     },
     {
      "id": "1-2-1",
      "kind": "area",
      "act": 1,
      "row": 2,
      "x": 0.808,
      "y": 0.25,
      "next": [
       "1-3-1",
       "1-3-2"
      ],
      "area": "heights",
      "tier": 1.5,
      "boss": "regent",
      "label": "THE CROWN HEIGHTS",
      "icon": "area",
      "variant": "heights.frozen",
      "condition": "frozen",
      "cond": "THE GILDED FROST"
     },
     {
      "id": "1-3-0",
      "kind": "event",
      "act": 1,
      "row": 3,
      "x": 0.205,
      "y": 0.375,
      "next": [
       "1-4-0"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "1-3-1",
      "kind": "event",
      "act": 1,
      "row": 3,
      "x": 0.483,
      "y": 0.375,
      "next": [
       "1-4-0",
       "1-4-1"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "1-3-2",
      "kind": "merchant",
      "act": 1,
      "row": 3,
      "x": 0.804,
      "y": 0.375,
      "next": [
       "1-4-1"
      ],
      "label": "MERCHANT",
      "icon": "merchant"
     },
     {
      "id": "1-4-0",
      "kind": "area",
      "act": 1,
      "row": 4,
      "x": 0.152,
      "y": 0.5,
      "next": [
       "1-5-0"
      ],
      "area": "nave",
      "tier": 3.5,
      "boss": "deacon",
      "label": "THE DROWNED NAVE",
      "icon": "area",
      "variant": "nave.eclipse",
      "condition": "eclipse",
      "cond": "THE DARK SERMON"
     },
     {
      "id": "1-4-1",
      "kind": "area",
      "act": 1,
      "row": 4,
      "x": 0.8,
      "y": 0.5,
      "next": [
       "1-5-1"
      ],
      "area": "undercroft",
      "tier": 3.5,
      "boss": "ossuary",
      "label": "THE UNDERCROFT",
      "icon": "area",
      "variant": "undercroft.flooded",
      "condition": "flooded",
      "cond": "THE DROWNED CRYPTS"
     },
     {
      "id": "1-5-0",
      "kind": "trial",
      "act": 1,
      "row": 5,
      "x": 0.153,
      "y": 0.625,
      "next": [
       "1-6-0",
       "1-6-1"
      ],
      "label": "TRIAL",
      "icon": "trial",
      "area": "market",
      "tier": 6
     },
     {
      "id": "1-5-1",
      "kind": "event",
      "act": 1,
      "row": 5,
      "x": 0.829,
      "y": 0.625,
      "next": [
       "1-6-1"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "1-6-0",
      "kind": "area",
      "act": 1,
      "row": 6,
      "x": 0.206,
      "y": 0.75,
      "next": [
       "1-7-0",
       "1-7-1"
      ],
      "area": "docks",
      "tier": 5.5,
      "boss": "harbormaster",
      "label": "MIREWATER DOCKS",
      "icon": "area",
      "variant": "docks.fog",
      "condition": "fog",
      "cond": "THE GREY HARBOUR"
     },
     {
      "id": "1-6-1",
      "kind": "area",
      "act": 1,
      "row": 6,
      "x": 0.816,
      "y": 0.75,
      "next": [
       "1-7-1"
      ],
      "area": "market",
      "tier": 5.5,
      "boss": "tallow",
      "label": "LANTERN ROW",
      "icon": "area",
      "variant": "market.plague",
      "condition": "plague",
      "cond": "THE WAX PLAGUE"
     },
     {
      "id": "1-7-0",
      "kind": "shrine",
      "act": 1,
      "row": 7,
      "x": 0.172,
      "y": 0.875,
      "next": [
       "1-8-0"
      ],
      "label": "SHRINE",
      "icon": "shrine"
     },
     {
      "id": "1-7-1",
      "kind": "merchant",
      "act": 1,
      "row": 7,
      "x": 0.801,
      "y": 0.875,
      "next": [
       "1-8-0"
      ],
      "label": "MERCHANT",
      "icon": "merchant"
     },
     {
      "id": "1-8-0",
      "kind": "boss",
      "act": 1,
      "row": 8,
      "x": 0.5,
      "y": 1,
      "next": [],
      "area": "belfry",
      "tier": 7,
      "boss": "silence",
      "label": "THE BELFRY",
      "icon": "boss",
      "variant": "belfry.storm",
      "condition": "storm",
      "cond": "THE STORM ON THE LEADS"
     }
    ],
    "start": [
     "1-0-0"
    ],
    "rows": 9,
    "name": "THE CITY"
   },
   "at": "1-2-0",
   "visited": [
    "1-0-0",
    "1-1-1",
    "1-2-0"
   ],
   "cleared": [
    "1-0-0",
    "1-1-1",
    "1-2-0"
   ],
   "hp": 180,
   "maxHp": 220,
   "tonics": 2,
   "embers": 0,
   "boons": [],
   "echoes": [],
   "relics": [],
   "weapon": "wardenBlade",
   "curses": [],
   "flags": {},
   "talents": [],
   "rerolls": 0,
   "mercy": 0,
   "depth": 3,
   "tier": 1.5,
   "time": 0,
   "toll": 0,
   "blessing": null,
   "stats": {
    "kills": 0,
    "freed": 0,
    "healed": 0,
    "tonics": 0,
    "damageTaken": 0,
    "bosses": [
     "gaoler",
     "founder"
    ],
    "areas": [
     "gate",
     "foundry"
    ],
    "boons": 0,
    "shrines": 0,
    "perfects": 0,
    "elites": 0
   },
   "quest": {
    "active": []
   },
   "over": null,
   "metaTower": {
    "haggle": 0
   }
  }
 },
 "act3-in-progress": {
  "meta": {
   "v": 3,
   "unlocked": [
    "warden",
    "huntress",
    "bellbreaker"
   ],
   "mastery": {},
   "shards": 0,
   "tower": {},
   "challenges": {},
   "done": [],
   "codex": {
    "foes": {},
    "bosses": {
     "gaoler": 2,
     "tallow": 2,
     "silence": 2,
     "archon": 2,
     "frostgiant": 2
    },
    "boons": {},
    "echoes": {},
    "lore": {},
    "endings": []
   },
   "friends": [],
   "quests": {},
   "hints": {},
   "runs": 9,
   "best": {
    "act": 3,
    "depth": 11
   },
   "story": {
    "seen": {
     "tutorial": true,
     "crow": true,
     "opening": true
    }
   },
   "settings": {},
   "tolls": {
    "max": 0,
    "clear": -1
   },
   "toll": 0
  },
  "run": {
   "v": 3,
   "seed": 202,
   "hero": "huntress",
   "act": 3,
   "map": {
    "act": 3,
    "nodes": [
     {
      "id": "3-0-0",
      "kind": "shrine",
      "act": 3,
      "row": 0,
      "x": 0.5,
      "y": 0,
      "next": [
       "3-1-0",
       "3-1-1",
       "3-1-2"
      ],
      "start": true,
      "label": "SHRINE",
      "icon": "shrine"
     },
     {
      "id": "3-1-0",
      "kind": "event",
      "act": 3,
      "row": 1,
      "x": 0.165,
      "y": 0.25,
      "next": [
       "3-2-0"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "3-1-1",
      "kind": "event",
      "act": 3,
      "row": 1,
      "x": 0.476,
      "y": 0.25,
      "next": [
       "3-2-0",
       "3-2-1"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "3-1-2",
      "kind": "event",
      "act": 3,
      "row": 1,
      "x": 0.842,
      "y": 0.25,
      "next": [
       "3-2-1"
      ],
      "label": "EVENT",
      "icon": "event"
     },
     {
      "id": "3-2-0",
      "kind": "area",
      "act": 3,
      "row": 2,
      "x": 0.163,
      "y": 0.5,
      "next": [
       "3-3-0"
      ],
      "area": "marsh",
      "tier": 12.5,
      "boss": "bogmother",
      "label": "THE WEEPING MARSH",
      "icon": "area",
      "variant": "marsh.frozen",
      "condition": "frozen",
      "cond": "THE MARSH FROZEN"
     },
     {
      "id": "3-2-1",
      "kind": "area",
      "act": 3,
      "row": 2,
      "x": 0.819,
      "y": 0.5,
      "next": [
       "3-3-0"
      ],
      "area": "spire",
      "tier": 12.5,
      "boss": "clockmaster",
      "label": "THE CLOCKWORK SPIRE",
      "icon": "area",
      "variant": "spire.burning",
      "condition": "burning",
      "cond": "THE OVERHEATED WORKS"
     },
     {
      "id": "3-3-0",
      "kind": "shrine",
      "act": 3,
      "row": 3,
      "x": 0.5,
      "y": 0.75,
      "next": [
       "3-4-0"
      ],
      "label": "SHRINE",
      "icon": "shrine"
     },
     {
      "id": "3-4-0",
      "kind": "boss",
      "act": 3,
      "row": 4,
      "x": 0.5,
      "y": 1,
      "next": [],
      "area": "empyrean",
      "tier": 14,
      "boss": "wheel",
      "label": "THE EMPYREAN",
      "icon": "boss",
      "variant": "empyrean.eclipse",
      "condition": "eclipse",
      "cond": "THE UNLIT HEAVEN"
     }
    ],
    "start": [
     "3-0-0"
    ],
    "rows": 5,
    "name": "THE WHEEL"
   },
   "at": "3-0-0",
   "visited": [
    "1-0-0",
    "1-1-1",
    "1-2-0",
    "1-3-1",
    "1-4-1",
    "1-5-1",
    "1-6-1",
    "1-7-0",
    "1-8-0",
    "2-0-0",
    "2-1-2",
    "2-2-1",
    "2-3-1",
    "2-4-0",
    "2-5-1",
    "2-6-0",
    "3-0-0"
   ],
   "cleared": [
    "1-0-0",
    "1-1-1",
    "1-2-0",
    "1-3-1",
    "1-4-1",
    "1-5-1",
    "1-6-1",
    "1-7-0",
    "1-8-0",
    "2-0-0",
    "2-1-2",
    "2-2-1",
    "2-3-1",
    "2-4-0",
    "2-5-1",
    "2-6-0"
   ],
   "hp": 180,
   "maxHp": 220,
   "tonics": 2,
   "embers": 0,
   "boons": [],
   "echoes": [],
   "relics": [],
   "weapon": "nightCrossbow",
   "curses": [],
   "flags": {},
   "talents": [],
   "rerolls": 0,
   "mercy": 0,
   "depth": 17,
   "tier": 11,
   "time": 0,
   "toll": 0,
   "blessing": null,
   "stats": {
    "kills": 0,
    "freed": 0,
    "healed": 0,
    "tonics": 0,
    "damageTaken": 0,
    "bosses": [
     "gaoler",
     "regent",
     "founder",
     "tallow",
     "silence",
     "frostgiant",
     "sandwyrm",
     "archon"
    ],
    "areas": [
     "gate",
     "heights",
     "foundry",
     "market",
     "belfry",
     "frostmarch",
     "ashdunes",
     "abyss"
    ],
    "boons": 0,
    "shrines": 4,
    "perfects": 0,
    "elites": 0
   },
   "quest": {
    "active": []
   },
   "over": null,
   "metaTower": {
    "haggle": 0
   }
  }
 },
 "all-wardens": {
  "meta": {
   "v": 3,
   "unlocked": [
    "warden",
    "huntress",
    "bellbreaker",
    "lamplighter",
    "kestrel",
    "hollis",
    "wren",
    "penitent",
    "bellchoir"
   ],
   "mastery": {
    "warden": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "riposte"
     ]
    },
    "huntress": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "stillhand"
     ]
    },
    "bellbreaker": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "aftershock"
     ]
    },
    "lamplighter": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "kindling"
     ]
    },
    "kestrel": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "backstab"
     ]
    },
    "hollis": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "colddeep"
     ]
    },
    "wren": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "chorus"
     ]
    },
    "penitent": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "painanswered"
     ]
    },
    "bellchoir": {
     "xp": 1500,
     "level": 4,
     "talents": [
      "choirround"
     ]
    }
   },
   "shards": 0,
   "tower": {},
   "challenges": {
    "kestrel_gaoler": 1,
    "kestrel_free": 1,
    "hollis_crab": 1,
    "hollis_vesper": 1,
    "wren_noheal": 1,
    "wren_three": 1,
    "ash_shrines": 1,
    "ash_tallow": 1,
    "odran_silence": 1,
    "odran_carillon": 1,
    "isolde_tolling": 1,
    "isolde_rush": 1,
    "kill_hushed": 1,
    "kill_ghoul": 1,
    "kill_crab": 1,
    "kill_brute": 1,
    "kill_hound": 1,
    "kill_bat": 1,
    "kill_elite": 1,
    "kill_any": 1
   },
   "done": [
    "kestrel_gaoler",
    "kestrel_free",
    "hollis_crab",
    "hollis_vesper",
    "wren_noheal",
    "wren_three",
    "ash_shrines",
    "ash_tallow",
    "odran_silence",
    "odran_carillon",
    "isolde_tolling",
    "isolde_rush",
    "kill_hushed",
    "kill_ghoul",
    "kill_crab",
    "kill_brute",
    "kill_hound",
    "kill_bat",
    "kill_elite",
    "kill_any"
   ],
   "codex": {
    "foes": {},
    "bosses": {},
    "boons": {},
    "echoes": {},
    "lore": {},
    "endings": []
   },
   "friends": [
    "huntress",
    "bellbreaker"
   ],
   "quests": {},
   "hints": {},
   "runs": 40,
   "best": {
    "act": 0,
    "depth": 0
   },
   "story": {
    "seen": {
     "tutorial": true,
     "crow": true,
     "opening": true
    }
   },
   "settings": {},
   "tolls": {
    "max": 0,
    "clear": -1
   },
   "toll": 0
  },
  "run": null
 },
 "expeditions": {
  "meta": {
   "v": 3,
   "unlocked": [
    "warden",
    "huntress",
    "bellbreaker"
   ],
   "mastery": {},
   "shards": 0,
   "tower": {},
   "challenges": {},
   "done": [],
   "codex": {
    "foes": {},
    "bosses": {
     "silence": 3,
     "regent": 2,
     "carillonneur": 1,
     "chancellor": 1
    },
    "boons": {},
    "echoes": {},
    "lore": {},
    "endings": []
   },
   "friends": [],
   "quests": {},
   "hints": {},
   "runs": 22,
   "best": {
    "act": 0,
    "depth": 0
   },
   "story": {
    "seen": {
     "tutorial": true,
     "crow": true,
     "opening": true
    }
   },
   "settings": {},
   "tolls": {
    "max": 0,
    "clear": -1
   },
   "toll": 0,
   "expedition": {
    "carillon": {
     "tries": 4,
     "cleared": 1
    },
    "vault": {
     "tries": 2,
     "cleared": 1
    }
   }
  },
  "run": null
 },
 "everything": {
  "meta": {
   "v": 3,
   "unlocked": [
    "warden",
    "huntress",
    "bellbreaker",
    "lamplighter",
    "kestrel",
    "hollis",
    "wren",
    "penitent",
    "bellchoir"
   ],
   "mastery": {},
   "shards": 0,
   "tower": {},
   "challenges": {},
   "done": [
    "kestrel_gaoler",
    "kestrel_free",
    "hollis_crab",
    "hollis_vesper",
    "wren_noheal",
    "wren_three",
    "ash_shrines",
    "ash_tallow",
    "odran_silence",
    "odran_carillon",
    "isolde_tolling",
    "isolde_rush",
    "kill_hushed",
    "kill_ghoul",
    "kill_crab",
    "kill_brute",
    "kill_hound",
    "kill_bat",
    "kill_elite",
    "kill_any",
    "boss_any",
    "boss_ten",
    "boss_fifty",
    "boss_ronin",
    "boss_smiling",
    "boss_mother",
    "boss_saint",
    "boss_crab_kestrel",
    "boss_ronin_carmine",
    "boss_gaoler_bram",
    "boss_tallow_ash",
    "boss_saint_hollis",
    "boss_mother_vesper",
    "boss_guest_wren",
    "boss_silence",
    "boss_archon",
    "boss_notonic",
    "boss_flawless",
    "area_flawless",
    "area_twenty",
    "act3",
    "ending_any",
    "ending_all",
    "runs_ten",
    "res_crown",
    "res_duo",
    "res_five",
    "res_all",
    "legendary",
    "echo_three",
    "perfect_hundred",
    "notonic_act",
    "events_twenty",
    "allies"
   ],
   "codex": {
    "foes": {},
    "bosses": {
     "gaoler": 4,
     "tallow": 4,
     "harbormaster": 4,
     "deacon": 4,
     "ossuary": 4,
     "founder": 4,
     "regent": 4,
     "silence": 4,
     "frostgiant": 4,
     "sandwyrm": 4,
     "lich": 4,
     "archon": 4,
     "bogmother": 4,
     "clockmaster": 4,
     "wheel": 4,
     "seraph": 4,
     "firstfounder": 4,
     "god": 4,
     "carillonneur": 4,
     "chancellor": 4
    },
    "boons": {},
    "echoes": {
     "gaoler": true,
     "tallow": true,
     "harbormaster": true,
     "deacon": true,
     "ossuary": true,
     "founder": true,
     "regent": true,
     "silence": true,
     "frostgiant": true,
     "sandwyrm": true,
     "lich": true,
     "archon": true,
     "bogmother": true,
     "clockmaster": true
    },
    "lore": {},
    "endings": [
     "dawn",
     "silence",
     "song"
    ]
   },
   "friends": [],
   "quests": {},
   "hints": {},
   "runs": 90,
   "best": {
    "act": 6,
    "depth": 17
   },
   "story": {
    "seen": {
     "tutorial": true,
     "crow": true,
     "opening": true,
     "recruit.kestrel": true,
     "recruit.ash": true,
     "recruit.hollis": true,
     "recruit.wren": true,
     "belfry.bell": true,
     "act1.end": true,
     "archon.post": true,
     "wheel.post": true,
     "seraph.post": true,
     "firstfounder.post": true,
     "road.short": true,
     "ngplus": true
    }
   },
   "settings": {},
   "tolls": {
    "max": 7,
    "clear": 6
   },
   "toll": 5
  },
  "run": null
 },
 "old-v2-save": {
  "v2": {
   "unlocked": [
    "warden",
    "huntress",
    "kestrel"
   ],
   "heroes": {
    "warden": {
     "level": 9
    },
    "huntress": {
     "level": 4
    }
   },
   "bosses": {
    "gate": true,
    "market": true,
    "belfry": true
   },
   "seen": {
    "recruit.kestrel": 1
   },
   "echoes": [
    "gaoler",
    "silence"
   ],
   "endings": [
    "dawn"
   ],
   "embers": 900,
   "bestiary": {
    "hushed": 40
   },
   "tutorial": true
  }
 }
};
