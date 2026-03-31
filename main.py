import dht
import machine
import time

sensor = dht.DHT11(machine.Pin(2))  # D4 = GPIO2

while True:
    sensor.measure()
    temp = sensor.temperature()
    hum = sensor.humidity()
    print("Temperature: {}°C  Humidity: {}%".format(temp, hum))
    time.sleep(5)
