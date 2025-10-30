import pyautogui
import cv2
import numpy as np
import time

referencia = "security_verification.png"

print("Procurando 'Security Verification' na tela...")
local = None
while local is None:
    try:
        local = pyautogui.locateOnScreen(referencia, confidence=0.7)
    except pyautogui.ImageNotFoundException:
        local = None
    time.sleep(0.5)

print("Imagem detectada! Buscando peça de quebra-cabeça...")

screenshot = pyautogui.screenshot()
frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

h, w, _ = frame.shape
largura_busca, altura_busca = 700, 500
x1, y1 = w // 2 - largura_busca // 2, h // 2 - altura_busca // 2
x2, y2 = x1 + largura_busca, y1 + altura_busca
roi = frame[y1:y2, x1:x2].copy()

gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
gray_blur = cv2.GaussianBlur(gray, (5,5), 0)
edges = cv2.Canny(gray_blur, 100, 200)

contornos, _ = cv2.findContours(edges.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
contornos = sorted(contornos, key=lambda c: cv2.boundingRect(c)[0])  

pecas_detectadas = []

for c in contornos:
    if cv2.contourArea(c) < 500:
        continue

    mask = np.zeros_like(gray)
    cv2.drawContours(mask, [c], -1, 255, -1)
    media_interior = cv2.mean(gray, mask=mask)[0]
    peri = cv2.arcLength(c, True)
    approx = cv2.approxPolyDP(c, 0.02*peri, True)
    mask_contorno = np.zeros_like(gray)
    cv2.drawContours(mask_contorno, [approx], -1, 255, 2)
    media_contorno = cv2.mean(gray, mask=mask_contorno)[0]

    if abs(media_contorno - media_interior) > 40:
        x, y, w_c, h_c = cv2.boundingRect(c)
        centro = (x + w_c//2, y + h_c//2)
        pecas_detectadas.append((c, centro))  
        cv2.drawContours(roi, [c], -1, (0,255,0), 2)
        cv2.circle(roi, centro, 5, (0,255,0), -1)
    else:
        cv2.drawContours(roi, [c], -1, (255,0,0), 1)

print(f"Peças detectadas (verde = válidas, azul = ignoradas): {len(pecas_detectadas)}")

cv2.imwrite("pecas_detectadas.png", roi)
print("Imagem com peças detectadas salva como 'pecas_detectadas.png'.")

if pecas_detectadas:
    contorno_esquerda, centro_esquerda = pecas_detectadas[0] 
    pyautogui.moveTo(x1, y1) 
    pyautogui.mouseDown()
    pyautogui.moveTo(centro_esquerda[0]+x1, centro_esquerda[1]+y1, duration=0.3)
    pyautogui.mouseUp()
    print(f"Peça da esquerda selecionada em: {centro_esquerda}")
else:
    print("Nenhuma peça válida encontrada para seleção.")

pyautogui.click(local.left + local.width + 50, local.top + local.height // 2)
time.sleep(0.1)

print("Posições detectadas das peças:")
for i, (c, centro) in enumerate(pecas_detectadas):
    print(f"Peça {i+1}: {centro}")
