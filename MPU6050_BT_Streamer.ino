#include <Wire.h>
#include <MPU6050.h>
#include <SoftwareSerial.h>

MPU6050 imu;                   // Renamed object for uniqueness
SoftwareSerial BT(10, 11);     // RX, TX pins

void setup() {
  Serial.begin(9600);
  BT.begin(9600);
  Wire.begin();

  Serial.println("Initializing MPU6050...");
  imu.initialize();

  if (imu.testConnection()) {
    Serial.println("MPU6050 ready!");
  } else {
    Serial.println("Error: MPU6050 not detected!");
    while (1); // Halt
  }
}

void loop() {
  int16_t ax, ay, az, gx, gy, gz;
  imu.getMotion6(&ax, &ay, &az, &gx, &gy, &gz);

  // Send comma-separated motion data via Bluetooth
  BT.print(ax); BT.print(",");
  BT.print(ay); BT.print(",");
  BT.print(az); BT.print(",");
  BT.print(gx); BT.print(",");
  BT.print(gy); BT.print(",");
  BT.println(gz);

  delay(25); // ~40Hz refresh rate
}
