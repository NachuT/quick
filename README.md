# Aspectum
**The first VR app to truly support the colorblind differentiate between colors and see our world .**
<p align="center">
  <img width="500" height="500" alt="Your paragraph text"
       src="https://github.com/user-attachments/assets/ef7b8a76-5117-4961-aa2d-7bfa75270a27" />
</p>
Check out the demo here:https://youtu.be/22uRZOzXkL0

## Features:
- Pure JavaScript and **GPU-accelerated WebGL fragment shaders** for high-speed, zero-latency (60 FPS) color correction, bypassing slow and complex WebAssembly compilation.
- Python LSTM for hyper-parameter tuning and gradient descent for smoothing.
- JavaScript API in background for describing objects in real world.
- VR-friendly side-by-side interface for Cardboard VR glasses.
## How to use:
- Open the link to the release of the app placed or in the Github description
- If Using VR mode place phone into glasses
- Tap the Screen to call description API (NOTE: For this you need to open up your settings to allowing for TTS to work)
## How it works:
- Converts the RGB that the camera sees into an HSV shifting algorithm based on a piecewise function
- Uses features from the 2 Python models which includes intensity hyperparameter and gradient descent smoothing and applys that to the output image
- 2 canvases are created on the frontend which duplicate the view from the camera
- Gvies an effect of VR and from here there is also an event listener placed on the frontend
- When clicked it prompts a response to the proxy API which calls a Llamma model(Openrouter) thus returning JSON text which is then read aloud
## AI Use
- AI was used to debug code as well as create the logo design
## How to Contribute
- Run ```git clone``` on the repo
- Place one of your Open Router API Keys where it prompts you for it
- Then```npm install``` in both folders then ```npm run dev``` to create the nescassary local servers
- Start testing!
## Thanks
Thanks to the various researchers since the 1990s that have been developing and refining the algorithms that I built this project on top of.
