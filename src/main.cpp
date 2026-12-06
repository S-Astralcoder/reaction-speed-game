#include <Arduino.h>
#include<Wire.h>
#include <Adafruit_GFX.h>
#include<Adafruit_SSD1306.h>
#include <vector>
#include <numeric>
#define SCL 32
#define SDL 33

#define RST -1

#define DISPLAY_WIDTH 128
#define DISPLAY_HEIGHT 64

#define LED 4
#define BUTTON 16

Adafruit_SSD1306 display(DISPLAY_WIDTH, DISPLAY_HEIGHT, &Wire, RST);


void setup(){
    Serial.begin(115200);
    Wire.begin(SDL, SCL);
    while (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
        Serial.println("Failed to Connect to SSD1306!");
        delay(100);
    }

    pinMode(LED, OUTPUT);
    pinMode(BUTTON, INPUT_PULLUP);

}


void loop(){

}
