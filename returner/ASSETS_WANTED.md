# Art to make in ChatGPT for the Varric fight

Right now every attack moves cut-out parts of one still picture. With a few real poses per
character, I can build actual animation: wind-up → strike → follow-through → recover, with
smears, afterimages and impact frames between the poses.

## Rules for every image (paste these into each request)

1. **Attach your reference picture** (the Varric fight screen) every time, and say which
   character it is. That keeps the style and design the same.
2. **One character, one pose, per image.** ChatGPT can't keep a whole sprite sheet consistent,
   but it can keep one pose consistent.
3. **Transparent background.** If it won't do transparent, use a plain flat **#00FF00 green**
   background. No floor, no shadow, no scenery.
4. **Whole body in frame,** feet included, weapon fully visible, empty space all round.
   Nothing cut off at the edges.
5. **Same side view and facing as the reference:** the heroes face **right**, Varric faces **left**.
6. **No effects drawn in:** no glow trails, sparks, slash arcs or magic. I add those myself, so they
   match the rest of the game.
7. Square image (1024×1024) is fine. Name the files like the list below (for example `ronan_strike.png`).

### Prompt to copy

> Using the attached picture as the style and character reference, draw **[CHARACTER]** from it
> in the same dark-fantasy pixel-art style, same colours, same outfit and proportions,
> full body, side view facing **[right / left]**, in this pose: **[POSE]**.
> One character only. Transparent background (or flat pure green #00FF00), no shadow, no floor,
> no effects, no text. Whole body and weapon inside the frame with margin around it.

## The list (start with Priority 1. It makes the biggest difference)

### Priority 1: Varric (faces left)
| File | Pose |
|---|---|
| `varric_windup.png` | Sword pulled back over his shoulder, weight on the back foot, cape swept back |
| `varric_slash.png` | Just after a big horizontal slash: sword low and across his body, cape flaring forward |
| `varric_overhead.png` | Sword raised straight up with both hands above his head |
| `varric_thrust.png` | Lunging forward, sword pointed straight ahead at the enemy |
| `varric_leap.png` | In the air mid-jump, knees bent, sword held high |
| `varric_land.png` | Landing in a low crouch, sword driven into the ground |
| `varric_guard.png` | Defensive stance, sword held vertical in front of him (catching a strike) |
| `varric_stagger.png` | Knocked back, leaning away, one hand off the sword |
| `varric_kneel.png` | On one knee, leaning on the sword, exhausted (when he's Broken) |

### Priority 1: Ronan (faces right)
| File | Pose |
|---|---|
| `ronan_ready.png` | Crouched, sword drawn back low behind him, about to spring forward |
| `ronan_strike.png` | Full lunge, arm and sword fully extended forward, back leg straight |
| `ronan_upslash.png` | Rising slash finished: sword high above, body twisted upward |
| `ronan_dash.png` | Running fast, leaning far forward, scarf streaming behind |
| `ronan_parry.png` | Sword held up across his body blocking a heavy blow |
| `ronan_hurt.png` | Hit and recoiling backward |
| `ronan_down.png` | Down on one knee, wounded |

### Priority 2: Lys (faces right)
| File | Pose |
|---|---|
| `lys_cast_raise.png` | Staff raised high above her head with both hands |
| `lys_cast_point.png` | Staff thrust forward, pointing at the enemy |
| `lys_channel.png` | Staff planted, one hand open in front of her, robes blowing |
| `lys_hurt.png` | Hit and recoiling backward |
| `lys_down.png` | Kneeling, holding the staff to stay up |

### Priority 2: Baird (faces right)
| File | Pose |
|---|---|
| `baird_guard.png` | Shield raised high in front of him, braced, low stance |
| `baird_bash.png` | Charging forward shoulder-first behind the shield |
| `baird_slam.png` | Jumping up, shield raised to slam it down into the ground |
| `baird_hurt.png` | Hit and staggering back behind the shield |
| `baird_down.png` | Down on one knee behind the shield |

### Priority 3: extras
| File | What |
|---|---|
| `varric_p2.png` | Varric in phase two: same pose as the reference but armour cracked with glowing pink-gold fissures, cape torn and floating upward |
| `merchant.png` | A merchant character for the shop scene where you buy or leave Skybreaker (full body, side view facing right) |
| `merchant_portrait.png` | The merchant's face, close-up, square, for the dialogue panel |

## What ChatGPT can't do (and isn't needed)
- **Music:** I need real tracks for that (or I keep the placeholder loops). Any free (CC0)
  dark-fantasy battle track you like works.
- **Effects** (slashes, sparks, magic): I make those in code, as I did for the current ones.

Send them in any order. Each one goes in as soon as it arrives. Even Varric's 9 poses alone
will change how the fight feels.
