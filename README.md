<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="art/hero-wide-dark-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="art/hero-wide-light-still.svg">
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="art/hero-phone-dark.svg">
  <source media="(max-width: 640px)" srcset="art/hero-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="art/hero-wide-dark.svg">
  <img width="100%" src="art/hero-wide-light.svg" alt="Animation: a stick figure does five barbell squats while the camera circles around it. The knee angle in 3D and the knee angle in the camera image are shown side by side and drift apart whenever the camera looks from the front or the back.">
</picture>

Every squat goes equally deep. Only the camera moves, and that is enough to make a bent knee look straight. One phone camera is all [PoseCoach](https://github.com/Ashwin-AIAS/posecoach) has, so I run into this problem there.

I am a master student in AI Engineering of Autonomous Systems at TH Ingolstadt in Germany. I work on computer vision and on systems built around language models. My thesis is on 3D perception, segmentation and object detection.

**I am looking for a full-time role from May 2027, and a working student role until then.** Write to me at [mashwinvignesh@gmail.com](mailto:mashwinvignesh@gmail.com) or on [LinkedIn](https://linkedin.com/in/ashwin-aias).

## Projects

<picture><source media="(prefers-color-scheme: dark)" srcset="art/posecoach-dark.svg"><img align="left" width="360" src="art/posecoach-light.svg" alt="One frame travels from the phone to a server and back in 269 ms. On the phone alone it takes 75 ms."></picture>

<h3><a href="https://github.com/Ashwin-AIAS/posecoach">PoseCoach</a></h3>

Checks gym form through a phone camera: joint angles, a form score and a rep count.

A frame takes 269 ms to the server and back, 210 ms of it network. In a first test, the same model in an iPhone browser took 75 ms.

<br clear="both">

<picture><source media="(prefers-color-scheme: dark)" srcset="art/rag-dark.svg"><img align="left" width="360" src="art/rag-light.svg" alt="Two rankings of the same passages, one by meaning and one by keyword, merge into one list."></picture>

<h3><a href="https://github.com/Ashwin-AIAS/rag-foundation-pgvector">Document search with sources</a></h3>

Answers questions about your documents and cites the passages. [Open the live app](https://rag-foundation-pgvector.vercel.app/).

It ranks passages by meaning (pgvector) and by keyword (PostgreSQL), then merges both rankings by position.

<br clear="both">

<picture><source media="(prefers-color-scheme: dark)" srcset="art/fusion-dark.svg"><img align="left" width="360" src="art/fusion-light.svg" alt="Scattered camera positions, denser LiDAR positions, and the smooth track a Kalman filter estimates from them."></picture>

<h3><a href="https://github.com/Ashwin-AIAS/Lidar-Camera-Radar">Camera, LiDAR and radar tracking</a></h3>

A Kalman filter follows one object with three simulated sensors that report at different rates.

The picture is its real output. The camera (pink) is 2.4 m off, LiDAR (blue) 0.28 m, the fused track 0.16 m.

<br clear="both">

<picture><source media="(prefers-color-scheme: dark)" srcset="art/minicnn-dark.svg"><img align="left" width="360" src="art/minicnn-light.svg" alt="A 3 by 3 window slides over an image and each position becomes one column of a matrix."></picture>

<h3><a href="https://github.com/Ashwin-AIAS/Mini-CNN-Framework">Mini-CNN in C++</a></h3>

LeNet-5 inference without an ML framework.

Copying each window into a matrix column (Im2Col) cut the time for 10,000 images from 7.32 s to 2.83 s. Another branch does the math in Int8, as a microcontroller would.

<br clear="both">

<picture><source media="(prefers-color-scheme: dark)" srcset="art/jarvis-dark.svg"><img align="left" width="360" src="art/jarvis-light.svg" alt="A voice waveform turns into a typed terminal command and its output."></picture>

<h3><a href="https://github.com/Ashwin-AIAS/jarvis-terminal-agent">JARVIS</a></h3>

A terminal that listens. Whisper writes down what I say, and Claude picks one of nine tools to do it.

Every command passes a blocklist first, so anything with sudo in it never reaches the shell.

<br clear="both">

<picture><source media="(prefers-color-scheme: dark)" srcset="art/batswing-dark.svg"><img align="left" width="360" src="art/batswing-light.svg" alt="A bat drawn at equal time steps. The trail is thickest where the tip is fastest."></picture>

<h3><a href="https://github.com/Ashwin-AIAS/Yolo-Bat-swing-analysis-">Cricket bat swing analysis</a></h3>

Measures a swing from one video: peak speed, angular velocity, duration and smoothness.

I labeled the frames in Roboflow and fine-tuned YOLOv8 to find the bat. MediaPipe finds the arm.

<br clear="both">

## Tools

- **Vision:** PyTorch, OpenCV, Ultralytics YOLO, MediaPipe, ONNX Runtime
- **Language models:** Claude, Gemini and OpenAI APIs, LangChain, pgvector, ChromaDB, Neo4j
- **Building and shipping:** Python, C++, FastAPI, PostgreSQL, Docker, GitHub Actions, React

More about me is on my [portfolio](https://react-portfolio-theta-steel.vercel.app/). The pictures on this page are computed by the scripts in [art/src](art/src).
