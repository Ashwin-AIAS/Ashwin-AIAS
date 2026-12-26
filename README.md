<p><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 640px)" srcset="art/cloud-phone-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="art/cloud-wide-still.svg">
  <source media="(max-width: 640px)" srcset="art/cloud-phone.svg">
  <img width="100%" src="art/cloud-wide.svg" alt="Animation: one cloud of points turns into four scenes. A person squats with a barbell while the knee angle is measured, a scanned street shows a car and a pedestrian in 3D boxes, a cricket batter swings, and a question finds two passages in five pages.">
</picture></p>

I build computer vision systems and systems around language models, and I measure how well they work. I am a master student in AI Engineering of Autonomous Systems at TH Ingolstadt in Germany. My thesis is on 3D perception, segmentation and object detection.

**I am looking for a full-time role from May 2027, and a working student role until then.** Write to me at [mashwinvignesh@gmail.com](mailto:mashwinvignesh@gmail.com) or on [LinkedIn](https://www.linkedin.com/in/ashwin-aias/).

## PoseCoach

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="art/posecoach-still.webp">
  <img align="left" width="380" src="art/posecoach-live.webp" alt="Screen recording of PoseCoach in a gym. The skeleton locks on to my double biceps pose, turns from red to green, and the form score rises from 56 to above 80.">
</picture>

This is the app running on my phone. It finds my joints, measures the angles and scores the pose. Red means off, green means good.

It scores form for 18 exercises, counts reps, and has a coach you can ask questions.

The model was fast in the lab, but the live app felt slow. I timed every stage and found that the network took 210 of the 269 ms per frame. So I tried the same model in the phone's browser:

<p><img width="400" src="art/posecoach.svg" alt="One frame travels from the phone to a server and back in 269 ms. On the phone alone it takes 75 ms."></p>

The browser version is still an experiment.

[Open the live app](https://ashwintaibu-posecoach.hf.space) or [read how I measured it](https://github.com/Ashwin-AIAS/posecoach).

<br clear="both">

## More projects

<img align="left" width="380" src="art/minicnn.svg" alt="A 3 by 3 window slides over an image and each position becomes one column of a matrix.">

<h3><a href="https://github.com/Ashwin-AIAS/Mini-CNN-Framework">Mini-CNN in C++</a></h3>

LeNet-5 inference in C++, without an ML framework.

Copying each window into a matrix column (Im2Col, in the picture) cut the time for 10,000 images from 7.32&nbsp;s to 2.83&nbsp;s.

<br clear="both">

<img align="left" width="380" src="art/fusion.svg" alt="Scattered camera positions, denser LiDAR positions, and the smooth track a Kalman filter estimates from them.">

<h3><a href="https://github.com/Ashwin-AIAS/Lidar-Camera-Radar">Camera, LiDAR and radar tracking</a></h3>

A Kalman filter follows one object with three simulated sensors that report at different rates.

The picture is its output. The camera (pink) is 2.4 m off, LiDAR (blue) 0.28&nbsp;m, the fused track 0.16&nbsp;m.

<br clear="both">

<img align="left" width="380" src="art/rag.svg" alt="Two rankings of the same passages, one by meaning and one by keyword, merge into one list.">

<h3><a href="https://github.com/Ashwin-AIAS/rag-foundation-pgvector">Document search with sources</a></h3>

Answers questions about your documents and cites the passages it used.

It searches by meaning (pgvector) and by keyword (PostgreSQL), then merges both rankings. [Open the live app](https://rag-foundation-pgvector.vercel.app/).

<br clear="both">

<img align="left" width="380" src="art/batswing.svg" alt="A bat drawn at equal time steps. The trail is thickest where the tip is fastest.">

<h3><a href="https://github.com/Ashwin-AIAS/Yolo-Bat-swing-analysis-">Cricket bat swing analysis</a></h3>

Measures peak speed, angular velocity and smoothness of a swing from one video.

I labeled the frames in Roboflow and fine-tuned YOLOv8 to find the bat. MediaPipe finds the arm.

<br clear="both">

<img align="left" width="380" src="art/jarvis.svg" alt="A voice waveform turns into a typed terminal command and its output.">

<h3><a href="https://github.com/Ashwin-AIAS/jarvis-terminal-agent">JARVIS</a></h3>

Terminal control by voice. Whisper writes down what I say, and Claude picks one of nine tools to do it.

Every command passes a blocklist first, so anything with sudo in it never reaches the shell.

<br clear="both">

## Tools

- **Vision:** PyTorch, OpenCV, Ultralytics YOLO, MediaPipe, ONNX Runtime
- **Language models:** Claude, Gemini and OpenAI APIs, LangChain, pgvector, ChromaDB, Neo4j
- **Building and shipping:** Python, C++, FastAPI, PostgreSQL, Docker, GitHub Actions, React

More about me is on my [portfolio](https://react-portfolio-theta-steel.vercel.app/). The PoseCoach clip is a real recording. The other pictures, including the street scene, are computed by the scripts in [art/src](art/src).
