import cv2
import math
import numpy as np
import time
from hand import HandDetector
from virtualkeyboard import KeyboardVirtual, Keys

class MouseFinger:
    def __init__(self, camW, camH, detectList=[8, 12]):
        self.camW = camW
        self.camH = camH
        self.detectList = detectList
        self.mode = "Typing"
        
        self.plocX, self.plocY = 0, 0 
        self.clocX, self.clocY = 0, 0
        self.smoothness = 5
        self.frameR = 0  # no deadzone so cursor can reach outer keys

        self.virtualKeyboard = None
        self.keyStore = []
        self.holding = False

    def moveMouse(self):
        stime = 0
        detector = HandDetector(maxHands=1, modelComplexity=0)
        
        cap = cv2.VideoCapture(0)
        cap.set(3, self.camW)
        cap.set(4, self.camH)        

        window_name = "Virtual Keyboard"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

        last_click = 0
        last_blip = 0
        blip_interval = 1.0
        keyboard_initialized = False

        while True:
            success, img = cap.read()
            if not success: break
            
            img = cv2.flip(img, 1)
            h, w, c = img.shape
            
            if not keyboard_initialized:
                self.virtualKeyboard = KeyboardVirtual(w, h)
                self.keyStore = []
                for i, row in enumerate(self.virtualKeyboard.keyPos):
                    for j, coords in enumerate(row):
                        char = self.virtualKeyboard.keys[i][j]
                        x, y, kw = coords
                        self.keyStore.append(Keys((x, y), char, w=kw))
                keyboard_initialized = True
            
            img = detector.findHands(img)
            allHands = detector.findPosition(img, specific=self.detectList)

            is_clicking = False

            if allHands:
                hand = allHands[0]
                x8, y8 = 0, 0
                x12, y12 = 0, 0

                for tip in hand:
                    id, x, y = tip[0], tip[1], tip[2]
                    if id == 8: x8, y8 = x, y
                    if id == 12: x12, y12 = x, y
    
                screen_x = np.interp(x8, (self.frameR, w - self.frameR), (0, w))
                screen_y = np.interp(y8, (self.frameR, h - self.frameR), (0, h))
                screen_x = np.clip(screen_x, 0, w)
                screen_y = np.clip(screen_y, 0, h)
                
                self.clocX = self.plocX + (screen_x - self.plocX) / self.smoothness
                self.clocY = self.plocY + (screen_y - self.plocY) / self.smoothness
                
                self.plocX, self.plocY = self.clocX, self.clocY

                cv2.circle(img, (x8, y8), 15, (255, 0, 255), cv2.FILLED)
                
                length = math.hypot(x8 - x12, y8 - y12)
                if length < 35:
                    is_clicking = True
                    cv2.circle(img, (x8, y8), 15, (0, 255, 0), cv2.FILLED)
                else:
                    self.holding = False
            
            for key in self.keyStore:
                key.draw(img, self.clocX, self.clocY, is_clicking)

            if is_clicking and not self.holding and (time.time() - last_click) > 0.5:
                for key in self.keyStore:
                    clicked_char = key.is_clicked(self.clocX, self.clocY)
                    if clicked_char:
                        last_click = time.time()
                        if clicked_char == 'BSP':
                            self.virtualKeyboard.outputText = self.virtualKeyboard.outputText[:-1]
                        elif clicked_char == 'CLR':
                            self.virtualKeyboard.outputText = ""
                        else:
                            if self.virtualKeyboard.outputText.endswith('|'):
                                self.virtualKeyboard.outputText = self.virtualKeyboard.outputText[:-1]
                            self.virtualKeyboard.outputText += clicked_char
                        self.holding = True
                        break

            cv2.rectangle(img, (50, h - 80), (w - 50, h - 40), (0, 0, 0), cv2.FILLED)

            if time.time() - last_blip > blip_interval:
                if self.virtualKeyboard.outputText.endswith('|'):
                    self.virtualKeyboard.outputText = self.virtualKeyboard.outputText[:-1]
                else:
                    self.virtualKeyboard.outputText += '|'
                last_blip = time.time()
            cv2.putText(img, self.virtualKeyboard.outputText, (60, h - 45), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)

            etime = time.time()
            fps = 1 / (etime - stime) if (etime - stime) > 0 else 0

            stime = etime
            cv2.putText(img, f'FPS: {int(fps)}', (10, 30), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)

            cv2.imshow(window_name, img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
        cap.release()
        cv2.destroyAllWindows()

def main():
    mouseFinger = MouseFinger(1080, 720)
    mouseFinger.moveMouse()

if __name__ == "__main__":
    main()