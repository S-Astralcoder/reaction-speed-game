#include <Arduino.h>
#include<Wire.h>
#include <Adafruit_GFX.h>
#include<Adafruit_SSD1306.h>
#include <vector>
#include <numeric>

void display_welcome_and_press_to_start();
void display_get_ready();
void display_go();
void display_to_early_you_lose();
void display_final_score(const double &average_reaction_time);


#define SCL 32
#define SDL 33

#define RST -1

#define DISPLAY_WIDTH 128
#define DISPLAY_HEIGHT 64

#define LED 4
#define BUTTON 16

Adafruit_SSD1306 display(DISPLAY_WIDTH, DISPLAY_HEIGHT, &Wire, RST);


const int MAX_ROUND = 10; // max number of rounds for reaction time

// Game valuables
std::vector<int> REACTION_TIME_TRACKER_LIST = {}; // stores the per round reaction speed of entire round

bool GAME_STARTED = false;
bool WAITING_FOR_REACTION_CLICK = false;
int CURRENT_ROUND = 0;
double TOP_REACTION_TIME = -1;

unsigned long NEXT_REACTION_SIGNAL = -1;
unsigned long PREVIOUS_REACTION_SIGNAL = -1;

void setup(){
    Serial.begin(115200);
    Wire.begin(SDL, SCL);
    while (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
        Serial.println("Failed to Connect to SSD1306!");
        delay(100);
    }

    pinMode(LED, OUTPUT);
    pinMode(BUTTON, INPUT_PULLUP);
    REACTION_TIME_TRACKER_LIST.reserve(MAX_ROUND);
}


void loop(){
    if(!GAME_STARTED){
        delay(100);
        display_welcome_and_press_to_start();
        while(digitalRead(BUTTON)) delay(100);
        GAME_STARTED = true;
    }
    else {
        if (CURRENT_ROUND <= 10){
            if (NEXT_REACTION_SIGNAL == PREVIOUS_REACTION_SIGNAL){
                NEXT_REACTION_SIGNAL = millis() + random(2000, 4000);
                CURRENT_ROUND += 1;
                display_get_ready();
            }
            if (!WAITING_FOR_REACTION_CLICK && NEXT_REACTION_SIGNAL > PREVIOUS_REACTION_SIGNAL){
                display_go();
                WAITING_FOR_REACTION_CLICK = true;
            }

            if (!digitalRead(BUTTON)){
                if(!WAITING_FOR_REACTION_CLICK){
                    display_to_early_you_lose();
                    GAME_STARTED = false;
                    CURRENT_ROUND = 0;
                }
                else {
                    REACTION_TIME_TRACKER_LIST.push_back(millis() - NEXT_REACTION_SIGNAL);
                    WAITING_FOR_REACTION_CLICK = false;
                    PREVIOUS_REACTION_SIGNAL = NEXT_REACTION_SIGNAL;
                }

            }
        }
        else {
            double total_reaction_time = std::accumulate(REACTION_TIME_TRACKER_LIST.begin(), REACTION_TIME_TRACKER_LIST.end(), 0);
            double average_reaction_time = (total_reaction_time / 1000.0) / MAX_ROUND;
            if (TOP_REACTION_TIME == -1 || TOP_REACTION_TIME > average_reaction_time){
                TOP_REACTION_TIME = average_reaction_time;
            }
            display_final_score(average_reaction_time);
            GAME_STARTED = false;
            CURRENT_ROUND = 0;
            delay(2000);
        }

    }
}

void display_welcome_and_press_to_start()
{

}

void display_get_ready()
{
    digitalWrite(LED, LOW);
}

void display_go()
{
    digitalWrite(LED, HIGH);
}
