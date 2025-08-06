#include <Servo.h>
Servo servoX;
Servo servoY;

void setup() {
  Serial.begin(9600);        // Start Serial at 9600 baud
  servoX.attach(9);   
  servoY.attach(10);
  Serial.println("Ready");   // Optional: confirm Arduino is online
}

void loop() {
  if (Serial.available()) {
    String input = Serial.readStringUntil('\n'); // Read until newline
    int commaIndex = input.indexOf(',');

    if (commaIndex > 0) {
      int angleX = input.substring(0, commaIndex).toInt();
      int angleY = input.substring(commaIndex + 1).toInt();

      if (angleX >= 0 && angleX <= 180 && angleY >= 0 && angleY <= 180) {
        servoX.write(angleX);
        servoY.write(angleY);
        Serial.print("Moved to: ");
        Serial.print(angleX);
        Serial.print(", ");
        Serial.println(angleY);
      }
    }
  }
}
