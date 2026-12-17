// Pins capteurs
const int pinUltrasonic = 2;
const int pinLumiere = A1;
const int pinBatterie = A0;

// Seuils
const int seuilLumiere = 500;

// Référence de tension Arduino
const float Vref = 5.0;

// Choisir le facteur de division : 3.0 ou 10.0
const float facteurDivision = 3.0; // Mettre 10.0 si utilisé en mode x10

void setup() {
  Serial.begin(9600);
  pinMode(pinUltrasonic, INPUT);
}

void loop() {
  // Mesure de la tension batterie
  int valeurADC = analogRead(pinBatterie);

  // Conversion de la valeur ADC en tension (en utilisant map)
  int tensionLue = map(valeurADC, 0, 1023, 0, 5000);
  float tensionBatterie = tensionLue / 100.0; // Diviser par 100 pour obtenir la tension réelle

  int pourcentage = map(tensionBatterie * 100, 1140, 1500, 0, 100);
  pourcentage = constrain(pourcentage, 0, 100); // Limiter le pourcentage entre 0 et 100

  // Détection de présence bateau
  int etatBateau = digitalRead(pinUltrasonic);
  String bateau = (etatBateau == HIGH) ? "Oui" : "Non";

  // Lecture de la luminosité pour contrôle du lampadaire
  int valLumiere = analogRead(pinLumiere);
  String lampadaire = (valLumiere > seuilLumiere) ? "Eteint" : "Allume";

  // Envoi des données via port série
  Serial.print("Bateau:");
  Serial.print(bateau);
  Serial.print(";");

  Serial.print("Lampadaire:");
  Serial.print(lampadaire);
  Serial.print(";");

  Serial.print("Tension:");
  Serial.print(tensionBatterie);
  Serial.print("V;");

  Serial.print("Charge:");
  Serial.print(pourcentage);
  Serial.println("%;");

  delay(1000); // Attente 1 seconde avant la prochaine lecture
}
