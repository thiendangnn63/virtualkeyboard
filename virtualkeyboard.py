import cv2

class Keys:
    def __init__(self, coords, char, color=(125, 125, 125), w=50, h=50):
        self.x = int(coords[0])
        self.y = int(coords[1])
        self.char = char
        self.color = color
        self.w = int(w)
        self.h = int(h)
        self.hover_color = (0, 255, 0)
        self.click_color = (255, 0, 0)
    
    def is_hover(self, cursor_x, cursor_y):
        return (self.x < cursor_x < self.x + self.w) and \
               (self.y < cursor_y < self.y + self.h)
    
    def is_clicked(self, cursor_x, cursor_y):
        if self.is_hover(cursor_x, cursor_y):
            return self.char
        return None
    
    def draw(self, img, cursor_x, cursor_y, is_clicking=False):
        if self.is_hover(cursor_x, cursor_y):
            current_color = self.click_color if is_clicking else self.hover_color
        else:
            current_color = self.color

        overlay = img.copy()
        cv2.rectangle(overlay, (self.x, self.y), 
                     (self.x + self.w, self.y + self.h), current_color, -1)
        
        alpha = 0.6
        cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)

        text_size = cv2.getTextSize(self.char, cv2.FONT_HERSHEY_PLAIN, 2, 2)[0]
        text_x = self.x + (self.w - text_size[0]) // 2
        text_y = self.y + (self.h + text_size[1]) // 2

        cv2.putText(img, self.char, (text_x, text_y), 
                    cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 2)
        
class KeyboardVirtual:
    def __init__(self, screenW, screenH):
        self.keys = [
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', 'BSP'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', "'"],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'CLR'],
            [' ']
        ]
        self.outputText = ""
        self.keySize = 25
        self.keyW = screenW
        self.keyPos = self.calculateKeyPositions()

    def calculateKeyPositions(self):
        keyPos = []
        startY = 50
        margin = 50
        key_width = 50

        for row in self.keys:
            rowPos = []
            usable_width = self.keyW - (margin * 2)

            if len(row) == 1 and row[0] == ' ':  # spacebar spans usable width
                curr_x = margin
                rowPos.append((curr_x, startY, usable_width))
            else:
                total_key_width = key_width * len(row)
                if total_key_width < usable_width:
                    gap = (usable_width - total_key_width) / (len(row) + 1)
                    curr_x = margin + gap
                    spacing_x = key_width + gap
                else:
                    spacing_x = usable_width / len(row)
                    curr_x = margin

                for char in row:
                    rowPos.append((curr_x, startY, key_width))
                    curr_x += spacing_x

            keyPos.append(rowPos)
            startY += self.keySize + 50

        return keyPos