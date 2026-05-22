#include <emscripten.h>
#include <emscripten/bind.h>
#include <vector>
#include <algorithm>
#include <cmath>

class ColorCorrector {
private:
    int colorMode; // 0: Normal, 1: Protanopia Sim, 2: Deut Sim, 3: Trit Sim, 4: Protanopia Corr, 5: Deut Corr, 6: Trit Corr
    float contrast;
    float brightness;
    float saturationBoost;

public:
    ColorCorrector() : colorMode(0), contrast(2.0f), brightness(0.05f), saturationBoost(1.3f) {}

    void processImage(std::vector<uint8_t>& imageData, int width, int height) {
        for (int i = 0; i < width * height; i++) {
            int pixelIndex = i * 4;

            float r = imageData[pixelIndex] / 255.0f;
            float g = imageData[pixelIndex + 1] / 255.0f;
            float b = imageData[pixelIndex + 2] / 255.0f;

            if (colorMode == 0) {
                // Apply contrast/brightness correction only
                r = (r - 0.5f) * contrast + 0.5f + brightness;
                g = (g - 0.5f) * contrast + 0.5f + brightness;
                b = (b - 0.5f) * contrast + 0.5f + brightness;
            } else {
                // RGB to LMS
                float L = (17.8824f * r) + (43.5161f * g) + (4.11935f * b);
                float M = (3.45565f * r) + (27.1554f * g) + (3.86714f * b);
                float S = (0.0299566f * r) + (0.184309f * g) + (1.46709f * b);

                float l = L;
                float m = M;
                float s = S;

                // Simulate color blindness
                if (colorMode == 1 || colorMode == 4) { // Protanopia
                    l = 0.0f * L + 2.02344f * M - 2.52581f * S;
                    m = 0.0f * L + 1.0f * M + 0.0f * S;
                    s = 0.0f * L + 0.0f * M + 1.0f * S;
                } else if (colorMode == 2 || colorMode == 5) { // Deuteranopia
                    l = 1.0f * L + 0.0f * M + 0.0f * S;
                    m = 0.494207f * L + 0.0f * M + 1.24827f * S;
                    s = 0.0f * L + 0.0f * M + 1.0f * S;
                } else if (colorMode == 3 || colorMode == 6) { // Tritanopia
                    l = 1.0f * L + 0.0f * M + 0.0f * S;
                    m = 0.0f * L + 1.0f * M + 0.0f * S;
                    s = -0.395913f * L + 0.801109f * M + 0.0f * S;
                }

                // LMS to RGB
                float simR = (0.0809444479f * l) + (-0.130504409f * m) + (0.116721066f * s);
                float simG = (-0.0102485335f * l) + (0.0540193266f * m) + (-0.113614708f * s);
                float simB = (-0.000365296938f * l) + (-0.00412161469f * m) + (0.693511405f * s);

                simR = std::clamp(simR, 0.0f, 1.0f);
                simG = std::clamp(simG, 0.0f, 1.0f);
                simB = std::clamp(simB, 0.0f, 1.0f);

                float outR = r;
                float outG = g;
                float outB = b;

                if (colorMode >= 1 && colorMode <= 3) {
                    // Simulation only
                    outR = simR;
                    outG = simG;
                    outB = simB;
                } else if (colorMode >= 4 && colorMode <= 6) {
                    // Daltonize
                    float errR = r - simR;
                    float errG = g - simG;
                    float errB = b - simB;

                    float corrR = 0.0f;
                    float corrG = (errR * 0.7f) + (errG * 1.0f);
                    float corrB = (errR * 0.7f) + (errB * 1.0f);

                    outR = r + corrR;
                    outG = g + corrG;
                    outB = b + corrB;
                }

                // Apply contrast/brightness correction
                r = (outR - 0.5f) * contrast + 0.5f + brightness;
                g = (outG - 0.5f) * contrast + 0.5f + brightness;
                b = (outB - 0.5f) * contrast + 0.5f + brightness;
            }

            r = std::clamp(r, 0.0f, 1.0f);
            g = std::clamp(g, 0.0f, 1.0f);
            b = std::clamp(b, 0.0f, 1.0f);

            imageData[pixelIndex] = static_cast<uint8_t>(r * 255);
            imageData[pixelIndex + 1] = static_cast<uint8_t>(g * 255);
            imageData[pixelIndex + 2] = static_cast<uint8_t>(b * 255);
        }
    }

    void setColorMode(int mode) { colorMode = mode; }
    void setHueShift(float shift) { 
        // Dummy/compatibility function: map a hue shift to a colorMode if needed, or do nothing
        (void)shift;
    }
    void setContrast(float c) { contrast = c; }
    void setBrightness(float b) { brightness = b; }
    void setSaturationBoost(float s) { saturationBoost = s; }
};

ColorCorrector corrector;

extern "C" {
    EMSCRIPTEN_KEEPALIVE
    void processImageData(uint8_t* data, int width, int height) {
        std::vector<uint8_t> imageData(data, data + width * height * 4);
        corrector.processImage(imageData, width, height);

        for (int i = 0; i < width * height * 4; i++) {
            data[i] = imageData[i];
        }
    }

    EMSCRIPTEN_KEEPALIVE
    void setColorMode(int mode) {
        corrector.setColorMode(mode);
    }

    EMSCRIPTEN_KEEPALIVE
    void setHueShift(float shift) {
        corrector.setHueShift(shift);
    }

    EMSCRIPTEN_KEEPALIVE
    void setContrast(float contrast) {
        corrector.setContrast(contrast);
    }

    EMSCRIPTEN_KEEPALIVE
    void setBrightness(float brightness) {
        corrector.setBrightness(brightness);
    }

    EMSCRIPTEN_KEEPALIVE
    void setSaturationBoost(float boost) {
        corrector.setSaturationBoost(boost);
    }
}

using namespace emscripten;

EMSCRIPTEN_BINDINGS(color_correction) {
    class_<ColorCorrector>("ColorCorrector")
        .constructor<>()
        .function("processImage", &ColorCorrector::processImage)
        .function("setColorMode", &ColorCorrector::setColorMode)
        .function("setHueShift", &ColorCorrector::setHueShift)
        .function("setContrast", &ColorCorrector::setContrast)
        .function("setBrightness", &ColorCorrector::setBrightness)
        .function("setSaturationBoost", &ColorCorrector::setSaturationBoost);
}