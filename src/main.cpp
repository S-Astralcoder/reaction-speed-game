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
#define DISPLAY_HEIGHT 32

#define LED 4
#define BUTTON 16

Adafruit_SSD1306 display(DISPLAY_WIDTH, DISPLAY_HEIGHT, &Wire, RST);

unsigned long next_trigger_signal = -1;
unsigned long previous_trigger_signal = -1;


bool start_game = false;
bool triggered = false;
int round_count = 0;
double top_average_reaction_time = 1000;

std::vector<int> reaction_tracker = {};


void display_welcome_and_press_to_start(){

}


void display_wait(){

}

void display_go(){

}

void display_final_score(const double &average_reaction_time){

}


void setup(){
    Serial.begin(115200);
    Wire.begin(SDL, SCL);
    while (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
        Serial.println("Failed to Connect to SSD1306!");
        delay(100);
    }

    pinMode(LED, OUTPUT);
    pinMode(BUTTON, INPUT_PULLUP);
    reaction_tracker.reserve(10);
}


void loop(){
    if (start_game){
    if (round_count <= 10){
        if (next_trigger_signal == previous_trigger_signal){
            next_trigger_signal = millis() + random(2000, 5000);
            round_count += 1;
            Serial.println("Go");
        }
        unsigned long current_time = millis();
        if (current_time >= next_trigger_signal && !triggered){
            // trigger signal for press
            triggered = true;
            digitalWrite(LED, HIGH);

            // OLED 'GO' Signal
        }
        Serial.println(digitalRead(BUTTON));
        if (triggered && !digitalRead(BUTTON)){
            reaction_tracker.push_back(millis() - next_trigger_signal);
            triggered = false;
            previous_trigger_signal = next_trigger_signal;
            digitalWrite(LED, LOW);


            // OLED 'WAIT' signal
        }
    }
    else {
        start_game = false;
        double total_reaction_time = std::accumulate(reaction_tracker.begin(), reaction_tracker.end(), 0);
        double average_reaction_time = (total_reaction_time / 1000) / 10.0;
        if (average_reaction_time < top_average_reaction_time){
            top_average_reaction_time = average_reaction_time;
        }

    }}
    if (!start_game){
        while (true) {
            if(!digitalRead(LED)){
                start_game = true;
                break;
            }
        }
    }
}
