"""
  * три датчика линии (line_left / line_sensor / line_right)
  * камера (bot.camera.detect_sign() / bot.camera.detect_sign_with_conf())
  * моторы (bot.motors)
  * светодиодная лента (bot.leds)
  * энкодеры (bot.left_encoder / bot.right_encoder)
  * ик‑датчик расстояния Sharp: bot.sharp
  * вывод для отладки: bot.log("текст") — в симуляторе в лог, на роботе не выводится (используйте leds)
"""


def run_robot(bot):
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    YELLOW = (255, 255, 0)
    ORANGE = (255, 165, 0)
    OFF = (0, 0, 0)

    # Стартовый цвет
    bot.leds.fill(ORANGE)
    bot.leds.write()
    yield bot.sleep(0.5)

    bot.leds.fill(GREEN)
    bot.leds.write()
    yield bot.sleep(0.5)

    bot.leds.fill(OFF)
    bot.leds.write()
    yield bot.sleep(0.5)

    while True:
        # Читаем датчики линии
        line_left = bot.line_left.read()
        line_center = bot.line_sensor.read()
        line_right = bot.line_right.read()

        # Знак от камеры (ESP32‑S3) c уверенностью
        sign, conf = bot.camera.detect_sign_with_conf()
        # Масштабируем уверенность 0..100 → 0..300 (для вывода/игр)
        conf300 = min(conf * 3, 300)
        # Для наглядности выводим оба значения
        if sign is not None:
            print("Camera sign:", sign, "conf:", conf, "%  conf300:", conf300)

        
 

        # Порог для линии — подбирается по месту
        on_left = line_left < 3500
        on_center = line_center < 3500
        on_right = line_right < 3500



        # 2. Реакция на знаки (дети могут добавлять условия по conf / conf300)
        # Прошивка камеры уже сглаживает детекцию по времени:
        #  - примерно 10 кадров подряд одного класса дают conf ≈ 100
        # Здесь просто используем пороги по conf.
        if sign == "STOP" and conf >= 80:
            print("STOP sign, conf:", conf, "conf300:", conf300)
            bot.leds.fill(RED)
            bot.leds.write()
            bot.motors.move(30, 30)
            yield bot.sleep(4.0)
            bot.leds.fill(OFF)
            bot.leds.write()
            continue

        # GO тоже только при conf >= 80
        elif sign == "GO" and conf >= 80:
            print("GO sign -> forward, conf:", conf, "conf300:", conf300)
            bot.leds.fill(GREEN)
            bot.leds.write()
            bot.motors.move(30, -30)
            yield bot.sleep(1.5)
            bot.leds.fill(OFF)
            bot.leds.write()
            


        # 3. Логика по линии (простая P-подобная)
        if on_left and on_right:
            # оба датчика видят линию — вероятно перекресток / развилка
            print("Both line sensors on black -> stop briefly")
            bot.motors.stop()
            yield bot.sleep(0.3)

        elif on_left:
            # линия слева — поворачиваем влево
            bot.motors.move(-20, 20)

        elif on_right:
            # линия справа — поворачиваем вправо
            bot.motors.move(20, -20)

        else:
            # центр или ничего — едем прямо
            bot.motors.move(30, 30)

        # 3. Небольшая пауза, чтобы не грузить CPU
        yield bot.sleep(0.05)

