const int moisturePin = A0;

void setup() {
  Serial.begin(9600);      // For debugging to PC
  Serial1.begin(9600);     // To KINEIS module (adjust pins as per dev kit)
  delay(2000);
  Serial.println("Starting SewerCast IoT...");
}

void loop() {
  int sensorValue = analogRead(moisturePin);
  // Convert 0-1023 to a percentage (0-100%)
  int moisturePercent = map(sensorValue, 1023, 0, 0, 100); 
  
  Serial.print("Soil Moisture: ");
  Serial.print(moisturePercent);
  Serial.println("%");

  // Send to KINEIS (Check your specific dev kit documentation for exact AT command)
  // Usually looks something like this:
  Serial1.print("AT+SEND=");
  Serial1.println(moisturePercent); 

  delay(600000); // Wait 10 minutes between sends to save power/bandwidth
}
