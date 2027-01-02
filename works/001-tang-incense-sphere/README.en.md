[← Portfolio](../../README.en.md)　 /　 [简体中文](README.md) · **English**

# 001　 Will the Cup Stay Level?

**A Tang dynasty silver incense sphere** · Blender 4.5 LTS · Cycles · 32 seconds

[![The silver halves separate to reveal the gold cup and two nested rings](preview/open.gif)](film/landscape.mp4?raw=true)

How do you keep a cup of incense upright inside a sphere that can turn upside down?

The [Shaanxi History Museum](https://www.sxhm.com/collections/detail/9948) gives the sphere a diameter of just 45 mm. Look between the wings and curling vines and you can see the rim of a gold cup. Lift the silver case away and the mechanism comes into view.

**[Watch the landscape film](film/landscape.mp4?raw=true)** · [Portrait film](film/portrait.mp4?raw=true) · [Blender scene](Tang.blend?raw=true) · [Offline lab](Tang-Lab.zip?raw=true) · [4K poster](images/poster.jpg)

## Two rings, three pivots

[![Chased feathers and clusters of grapes on the pierced silver surface](preview/bird.jpg)](images/bird.png)

The pattern began as a flat drawing of a bird in flight among grapevines. Five repeats wrap around each hemisphere. The openings pass through the silver, revealing different parts of the cup as the camera moves. **The 140 openings per hemisphere belong to this design.** We did not count the openings on the original artifact.

[![Exploded view of the silver case, two concentric rings and gold cup](preview/exploded.jpg)](images/exploded.png)

The outer ring pivots inside the case. The inner ring connects it to the cup. Adjacent pivot axes meet at right angles. In the model, gravity pulls the cup back toward level because its center of mass sits below the pivot. The illustration separates the halves for clarity. The clasp and hinge remain visible. See the [National Museum of China’s account of the mechanism](https://www.chnmuseum.cn/yj/xscg/xslw/201812/t20181224_33175.shtml) for the arrangement of the rings.

## The same flip, fifteen times faster

[![Slow-motion comparison of the free gimbals on the left and a locked assembly on the right](preview/flip.gif)](images/comparison.png)

**The left assembly moves freely. The right assembly is locked.** Both cases turn through 180° about a fixed center. The locked cup ends upside down. The free cup stays upright, but watch closely after the case stops. The cup is still rocking.

| Flip duration | Peak free-cup tilt | Time to peak | Final locked tilt | Data |
| ---: | ---: | ---: | ---: | --- |
| 3.60 s | 0.39° | 1.912 s | 180° | [Slow run](source/baseline_3.6s.csv) |
| 0.24 s | 10.28° | 0.207 s | 180° | [Fast run](source/baseline_0.24s.csv) |

Tilt is the angle between the cup's upward normal and the vertical. Each run includes another 1.4 seconds of motion after the case stops. The table uses simulated time. The GIF is edited for viewing. **These are model predictions. They cannot tell us whether the original artifact would spill ash.**

### Try the experiment

1. Download [Tang-Lab.zip](Tang-Lab.zip?raw=true), extract it and open `Tang-Lab.html` in a recent version of Chrome or Safari. The model and solver run offline.
2. In the Chinese interface, choose **翻转实验** (experiment), **快翻** (fast flip), then **看峰值** (jump to peak). The case has yet to finish its turn.
3. Change only the bearing damping. Select **减半** (half) and the peak drops to 7.10°. Select **加倍** (double) and it reaches 17.86°. Use **导出数据** to save your curve as a CSV.

## Pick a camera angle in Blender

Open [Tang.blend](Tang.blend?raw=true) directly. The materials require no external textures. Press Space to play or Numpad `0` to leave the camera view. You can edit the cameras, meshes and joint keyframes. The final films add captions, readings and an original score.

| Frames | What to look for |
| --- | --- |
| [55](images/bird.png) · [143](images/whole.png) | Feather detail, the assembled sphere and its chain |
| [237](images/exploded.png) | Pivot axes between the separated halves |
| 346 · [514](images/comparison.png) · 519 | Slow and fast flips alongside the locked control |
| 610 · [742](images/closed.png) | Residual swing and reassembly |

## Sources and checks

[Xinhua](https://www.xinhuanet.com/2023-06/22/c_1129711715.htm) describes the 1970 discovery at Hejiacun in Xi’an and reports a diameter of 46 mm. This model uses the museum's 45 mm figure. The museum has previously [animated the mechanism](https://www.sxhm.com/info/news/detail/1334.html). This independent interpretation redraws the ornament and adds variable speed, adjustable damping and a locked control. It is not a museum-certified survey.

Run `node measure.mjs` from [source](source/) to regenerate the experiment. A separate numerical implementation agreed with both baseline curves to within 0.001° at the sampled times. Both implementations use the same assumed mass, inertia and damping. These quantities have yet to be measured on the original.

[Methods and build instructions](source/METHODS.en.md) · [36 parameter runs](source/sweep.csv) · [Numerical and animation checks](source/tests.txt)
