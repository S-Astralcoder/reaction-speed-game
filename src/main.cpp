#include <Arduino.h>
#include<Wire.h>
#include <Adafruit_GFX.h>
#include <vector>
#include <numeric>
#include "bitmap.h"
#include <Adafruit_SH110X.h>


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
#define TOUCH_SENSOR 18

Adafruit_SH1106G display(DISPLAY_WIDTH, DISPLAY_HEIGHT, &Wire, RST);


const int MAX_ROUND = 3; // max number of rounds for reaction time

// Game valuables
std::vector<int> REACTION_TIME_TRACKER_LIST = {}; // stores the per round reaction speed of entire round

bool GAME_STARTED = false;
bool WAITING_FOR_REACTION_CLICK = false;
int CURRENT_ROUND = 0;
double TOP_REACTION_TIME = -1;

unsigned long NEXT_REACTION_SIGNAL = 0;
unsigned long PREVIOUS_REACTION_SIGNAL = 0;

void setup(){
    Serial.begin(115200);
    Wire.begin(SDL, SCL);
    while (!display.begin(0x3C, true)) {
        Serial.println("Failed to Connect to SSD1306!");
        delay(100);
    }
    Serial.println("OLED Deleteted!");

    pinMode(LED, OUTPUT);
    pinMode(TOUCH_SENSOR, INPUT);
    REACTION_TIME_TRACKER_LIST.reserve(MAX_ROUND);
    Serial.println("Setup Complete!");
}


void loop(){
    if(!GAME_STARTED){
        delay(100);
        display_welcome_and_press_to_start();
        REACTION_TIME_TRACKER_LIST.clear();
        PREVIOUS_REACTION_SIGNAL = 0;
        NEXT_REACTION_SIGNAL = 0;

        while(!digitalRead(TOUCH_SENSOR)) delay(100);
        GAME_STARTED = true;
        while(digitalRead(TOUCH_SENSOR));
    }
    else {
        if (CURRENT_ROUND <= MAX_ROUND){
            if (NEXT_REACTION_SIGNAL == PREVIOUS_REACTION_SIGNAL){
                NEXT_REACTION_SIGNAL = millis() + random(2000, 4000);
                CURRENT_ROUND += 1;
                display_get_ready();
            }
            unsigned long CURRENT_TIME = millis();
            if (!WAITING_FOR_REACTION_CLICK && NEXT_REACTION_SIGNAL < CURRENT_TIME){
                display_go();
                WAITING_FOR_REACTION_CLICK = true;
            }

            if (digitalRead(TOUCH_SENSOR)){
                if(!WAITING_FOR_REACTION_CLICK){
                    display_to_early_you_lose();
                    GAME_STARTED = false;
                    WAITING_FOR_REACTION_CLICK = false;
                    CURRENT_ROUND = 0;
                    delay(500);
                }
                else {
                    REACTION_TIME_TRACKER_LIST.push_back(millis() - NEXT_REACTION_SIGNAL);
                    WAITING_FOR_REACTION_CLICK = false;
                    PREVIOUS_REACTION_SIGNAL = NEXT_REACTION_SIGNAL;
                    delay(500);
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
            while(!digitalRead(TOUCH_SENSOR)) delay(100);
        }

    }
}

void display_welcome_and_press_to_start()
{
    display.clearDisplay();
    display.drawBitmap(0, 0, BMP_WELCOME, DISPLAY_WIDTH, DISPLAY_HEIGHT, SH110X_WHITE);

    display.setTextSize(1);
    display.setTextColor(SH110X_BLACK);
    display.setCursor(22, 6);
    display.print(F("REACTION SPEED"));

    display.setTextColor(SH110X_WHITE);
    display.setCursor(56, 23);
    display.print(F("TEST YOUR"));
    display.setCursor(59, 34);
    display.print(F("REFLEXES"));

    display.setCursor(25, 51);
    display.print(F("PRESS TO START"));
    display.display();
}

void display_get_ready()
{
    digitalWrite(LED, LOW);
    display.clearDisplay();
    display.drawBitmap(0, 0, BMP_GET_READY, DISPLAY_WIDTH, DISPLAY_HEIGHT, SH110X_WHITE);

    display.setTextSize(1);
    display.setTextColor(SH110X_WHITE);
    display.setCursor(53, 21);
    display.print(F("GET READY!"));

    display.setCursor(54, 34);
    display.print(F("ROUND "));
    display.print(CURRENT_ROUND);
    display.print(F("/"));
    display.print(MAX_ROUND);
    display.display();
}

void display_go()
{
    digitalWrite(LED, HIGH);
    display.clearDisplay();
    display.drawBitmap(0, 0, BMP_GO, DISPLAY_WIDTH, DISPLAY_HEIGHT, SH110X_WHITE);

    display.setTextSize(2);
    display.setTextColor(SH110X_WHITE);
    display.setCursor(63, 24);
    display.print(F("GO!"));
    display.display();
}

void display_to_early_you_lose()
{
    digitalWrite(LED, LOW);
    display.clearDisplay();
    display.drawBitmap(0, 0, BMP_TOO_EARLY, DISPLAY_WIDTH, DISPLAY_HEIGHT, SH110X_WHITE);

    display.setTextSize(1);
    display.setTextColor(SH110X_WHITE);
    display.setCursor(52, 19);
    display.print(F("TOO EARLY!"));
    display.setCursor(55, 37);
    display.print(F("YOU LOSE!"));
    display.display();
    delay(1500);
}

void display_final_score(const double &average_reaction_time)
{
    digitalWrite(LED, LOW);
    display.clearDisplay();
    display.drawBitmap(0, 0, BMP_SCORE_FRAME, DISPLAY_WIDTH, DISPLAY_HEIGHT, SH110X_WHITE);

    const bool is_new_record = (TOP_REACTION_TIME < 0 || average_reaction_time <= TOP_REACTION_TIME);

    // Top banner title
    display.setTextSize(1);
    display.setTextColor(SH110X_BLACK);
    display.setCursor(31, 6);
    display.print(is_new_record ? F("NEW RECORD!") : F("FINAL SCORE"));

    // Trophy pedestal badge
    display.setTextColor(SH110X_WHITE);
    display.setCursor(11, 45);
    display.print(MAX_ROUND);
    display.print(F("R"));

    // Current Average card
    display.setTextColor(SH110X_BLACK);
    display.setCursor(40, 23);
    display.print(F("AVG"));

    display.setTextColor(SH110X_WHITE);
    display.setCursor(72, 23);
    display.print(average_reaction_time, 3);
    display.print(F("s"));

    // Top (Best) Average card
    display.setTextColor(SH110X_BLACK);
    display.setCursor(40, 44);
    display.print(F("TOP"));

    display.setTextColor(SH110X_WHITE);
    if (TOP_REACTION_TIME >= 0) {
        display.setCursor(72, 44);
        display.print(TOP_REACTION_TIME, 3);
        display.print(F("s"));
    } else {
        display.setCursor(81, 44);
        display.print(F("---"));
    }

    display.display();
}
