/*
 * Driver Drowsiness Detection System - Arduino Buzzer Control
 * =============================================================
 * 
 * This Arduino code receives signals from the Python drowsiness detection
 * system and controls a buzzer for audio alerts.
 * 
 * Connection:
 * ----------
 * Arduino Pin 7  -----> Buzzer Signal Pin
 * Arduino GND    -----> Buzzer GND
 * 
 * OR (using relay module):
 * ----------
 * Arduino Pin 7  -----> Relay Signal Pin
 * Arduino 5V     -----> Relay VCC
 * Arduino GND    -----> Relay GND
 * 
 * Communication Protocol:
 * -----------------------
 * The Arduino listens for serial commands from Python:
 * - '1' or HIGH -> Turn ON buzzer
 * - '0' or LOW  -> Turn OFF buzzer
 */

const int BUZZER_PIN = 7;    // Pin connected to buzzer/signal
const int LED_PIN = 13;      // Built-in LED for status indication

void setup() {
    // Initialize serial communication
    Serial.begin(9600);
    
    // Set pin modes
    pinMode(BUZZER_PIN, OUTPUT);
    pinMode(LED_PIN, OUTPUT);
    
    // Initial state - buzzer OFF
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_PIN, LOW);
    
    // Send ready message
    Serial.println("DROWSINESS_ALERT_SYSTEM_READY");
}

void loop() {
    // Check for incoming serial data
    if (Serial.available() > 0) {
        char command = Serial.read();
        
        switch (command) {
            case '1':
                // Drowsiness detected - Turn ON buzzer
                digitalWrite(BUZZER_PIN, HIGH);
                digitalWrite(LED_PIN, HIGH);
                Serial.println("ALERT_TRIGGERED");
                
                // Pulse pattern for attention
                for (int i = 0; i < 3; i++) {
                    digitalWrite(BUZZER_PIN, HIGH);
                    delay(200);
                    digitalWrite(BUZZER_PIN, LOW);
                    delay(100);
                }
                
                // Keep buzzer on for duration
                digitalWrite(BUZZER_PIN, HIGH);
                delay(2000);
                digitalWrite(BUZZER_PIN, LOW);
                digitalWrite(LED_PIN, LOW);
                Serial.println("ALERT_COMPLETED");
                break;
                
            case '0':
                // Turn OFF buzzer
                digitalWrite(BUZZER_PIN, LOW);
                digitalWrite(LED_PIN, LOW);
                break;
                
            case 'P':
                // Ping - check connection
                Serial.println("OK");
                break;
        }
    }
}

/*
 * Alternative: Standalone Mode with Motion Sensor
 * -------------------------------------------------
 * This version can work without Python by using IR sensor
 * to detect driver head position
 */

/*
const int IR_SENSOR_PIN = 2;   // IR sensor for face detection
const int BUZZER_PIN = 7;
const int THRESHOLD_TIME = 2000;  // 2 seconds

unsigned long closed_time = 0;
bool eye_closed = false;

void setup() {
    Serial.begin(9600);
    pinMode(BUZZER_PIN, OUTPUT);
    pinMode(IR_SENSOR_PIN, INPUT);
}

void loop() {
    int sensorValue = digitalRead(IR_SENSOR_PIN);
    
    if (sensorValue == LOW) {  // Eye closed / No face detected
        if (!eye_closed) {
            closed_time = millis();
            eye_closed = true;
        }
        
        // Check if closed for too long
        if (millis() - closed_time > THRESHOLD_TIME) {
            trigger_alarm();
        }
    } else {
        eye_closed = false;
        digitalWrite(BUZZER_PIN, LOW);
    }
    
    delay(100);
}

void trigger_alarm() {
    // Pulsing buzzer pattern
    for (int i = 0; i < 5; i++) {
        digitalWrite(BUZZER_PIN, HIGH);
        delay(300);
        digitalWrite(BUZZER_PIN, LOW);
        delay(200);
    }
}
*/
