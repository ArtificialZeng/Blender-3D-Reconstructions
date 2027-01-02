[English project page](../README.en.md) · [中文方法说明](METHODS.md)

# How the flip test works

The question is whether a suspended cup stays level when a sphere turns over. Both runs use the same path. Only the duration changes. The moving parts have inertia, so the angle can keep changing after the case has stopped.

## What comes from the artifact

The [Shaanxi History Museum record](https://www.sxhm.com/collections/detail/9948) lists a 45 mm diameter, a 75 mm chain and a total mass of 36 g. The model takes the first two as nominal dimensions. [Xinhua](https://www.xinhuanet.com/2023-06/22/c_1129711715.htm) gives a slightly different diameter of 46 mm. Neither source gives the inertia tensor or bearing friction used here. The mass of the whole artifact cannot be used as the mass of the inner cup.

The [National Museum of China](https://www.chnmuseum.cn/yj/xscg/xslw/201812/t20181224_33175.shtml) describes how the larger ring connects to the case and the smaller ring connects the larger ring to the cup. The [history of spherical incense burners](https://www.researchgate.net/publication/360968066_The_Religious_and_Technological_History_of_the_Tang_Dynasty_Spherical_Incense_Burner) discusses alternating pivot directions. The Shaanxi History Museum previously [presented the mechanism in a 3D animation](https://www.sxhm.com/info/news/detail/1334.html). This independent study adds a locked control, adjustable damping and downloadable time series.

The bird, grape and vine patterns were redrawn from published photographs. Five repeats form each hemisphere. The 140 openings per half, radii of 21.95 and 22.47 mm, cup diameter of about 28 mm, hinge details, surface finish and clearances describe this particular design. All geometry and materials were built procedurally. The exploded view separates the parts for visibility. It does not reproduce the sequence of opening a real clasp.

## Running the experiment

The [offline lab](../Tang-Lab.zip?raw=true) contains one HTML file. Extract it and open it in a browser supporting WebGL 2 and DecompressionStream. The simulation runs locally. The reference links require internet access.

| Control in the viewer | What it does |
| --- | --- |
| 观器 · 拆解 · 翻转实验 | Inspect the whole object, separate the parts, or run the comparison |
| 慢翻 · 快翻 | Choose the 3.60 s or 0.24 s input |
| 减半 · 基准 · 加倍 | Halve, reset or double the damping coefficient |
| 看峰值 | Jump to the largest free-cup tilt in the sampled run |
| 导出数据 | Download the current time series as CSV |

The viewer plays the flip over approximately 3.6 seconds of screen time. The readout and CSV use simulated seconds. Drag to rotate the camera, not the direction of gravity. The plot rescales to the free cup's peak. Both rigs share the same prescribed motion. The locked cup reaches 180° at the end of the flip.

## Coordinates and equations

All three pivots pass through a fixed center. Gravity points down the world Z axis with magnitude 9,810 mm/s². For duration D, let x be t/D clipped to [0,1]. Set u = 10x³ − 15x⁴ + 6x⁵. The case follows the rotation

    R₀ = Rz(0.28 sin(πu)) Ry(πu) Rx(0.53 sin(2πu))

The main rotation is 180°, with smaller yaw and rocking motions. Relative rotations from the case to the cup are Rx(q₁), Ry(q₂) and Rx(q₃) in local coordinates. All relative angles and rates start at zero. The control holds them at zero throughout. The reported tilt is the angle between the positive cup normal and world up. A level, upright cup reads 0°. A fully inverted cup reads 180°.

| Body | Ixx | Iyy | Izz | Center of mass |
| --- | ---: | ---: | ---: | --- |
| Outer ring | 435 | 435 | 870 | Pivot |
| Inner ring | 237 | 237 | 474 | Pivot |
| Gold cup | 790 | 790 | 770 | 6 mm below pivot along local Z |

The principal moments are assumed about the common pivot in g·mm². The effective cup mass is 6 g. The viscous torque on each hinge is −c q̇ with baseline c = 1,450 g·mm²/s. These are illustrative parameters chosen separately from the visual mesh.

The [JavaScript model](dynamics.mjs) projects angular momentum balance onto the upstream hinge axes for each body. A 3 × 3 system gives the accelerations, integrated using fourth-order Runge–Kutta at 600 Hz. The cup orientation follows from the composed rotations. The observation window includes 1.4 seconds after the flip.

| Flip time | Baseline peak | Time of peak | Half damping | Double damping |
| ---: | ---: | ---: | ---: | ---: |
| 3.60 s | 0.39144° | 1.91167 s | 0.19550° | 0.88728° |
| 0.24 s | 10.27842° | 0.20667 s | 7.10253° | 17.86430° |

For these two inputs, a fifteenfold increase in speed yields about 26 times the peak tilt. This comparison does not establish a general scaling law. The model omits translation, chain dynamics, dry friction, stops, collisions, fuel motion and combustion. It cannot determine whether ash would spill.

## Reproducing the results

Run the commands below from this directory. Node.js 22 and Python 3.12 were used for the numerical work. Blender 4.5.18 LTS was used for modeling. Run the Blender commands in background mode in a separate process, as the builder resets the scene.

1. **Compute** the six time series and 36 sensitivity checks. The script uses Node's standard library. It overwrites the JSON and CSV outputs in this directory.

   ```sh
   node measure.mjs
   ```

   In [series.json](series.json), t is time in seconds. yaw, B and C are the shell's Z, Y and X rotations. The x, y and z fields are the three **relative hinge angles** in X, Y, X order. All six input and hinge angles use radians. d and lock are the two reported tilts in degrees. The [parameter sweep](sweep.csv) includes the step frequency and the cup's center-of-mass offset.

2. **Cross-check** the baseline curves using a separate Lagrangian formulation. The [Python solver](verify.py) builds the kinetic energy matrix in six coordinates, uses complex-step differentiation and integrates with SciPy DOP853.

   ```sh
   python -m pip install -r requirements.txt
   python verify.py
   ```

   At the 600 Hz sample times, the maximum absolute discrepancies were below 0.000001° and 0.00016° for the slow and fast runs. Both calculations share the same physical assumptions. Their agreement tests the implementation only.

3. **Inspect or rebuild the scene.** The first command checks the shipped scene directly. The remaining commands generate the pattern and the animated scene from scratch. Use only a locally generated `tracery.dat`, which is a Python pickle.

   ```sh
   blender -b ../Tang.blend --python-exit-code 1 -P rigcheck.py
   python tracery.py
   blender --factory-startup -b --python-exit-code 1 -P build.py
   blender -b stage.blend --python-exit-code 1 -P rigcheck.py
   blender -b stage.blend -o //Tang_ -f 237
   ```

   The [rig check](rigcheck.py) compares 576 world-space inclinations in the two comparison shots with the numerical inputs. The maximum observed deviation was about 0.000014°. See [recorded checks](tests.txt). The packaged scene also contains viewing notes and a selected opening frame. Video titles, music and portrait framing were added in postproduction.

4. **Build the offline lab** from the newly generated scene. Run the export from this directory before changing to the viewer directory.

   ```sh
   blender -b stage.blend --python-exit-code 1 -P export.py
   cd viewer
   npm ci
   node bundle.cjs
   ```

   Open the resulting `source/Tang.html`. The viewer includes the Three.js MIT notice. The source covers scene generation, simulation and the viewer. It excludes raw soundtrack files and intermediate film frames.
