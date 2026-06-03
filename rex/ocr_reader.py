import pytesseract
import json
import cv2


class DataSearch(object):

    def __init__(self):
        pass
    
    @staticmethod
    def preprocess_for_ocr(img_path, area_util):
        # Carrega a imagem com OpenCV
        img = cv2.imread(img_path)

        # 1. Recorte manual (usando os valores que você já definiu)
        x, y, w, h = area_util
        crop = img[y:h, x:w]

        # 2. Tons de Cinza
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

        # 3. Aumentar o contraste e binarizar (Limiar de Otsu)
        # Isso vai deixar o fundo branco e as letras pretas bem nítidas
        _, thresh = cv2.threshold(
            gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 4. Redimensionar (O Tesseract ama imagens grandes)
        thresh = cv2.resize(thresh, None, fx=2, fy=2,
                            interpolation=cv2.INTER_CUBIC)

        return thresh

    def test_imageRead(self):
        pytesseract.pytesseract.tesseract_cmd = r'\Tesseract-OCR\tesseract.exe'
        path = r"\tests\proc-05-05"
        horas = []

        for i in range(0, 23):
            img_path = f"{path}\\CP{i}.jpg"
            try:
                # Processamento da imagem
                area_util = (160, 250, 4202, 2843)
                processed_img = self.preprocess_for_ocr(img_path, area_util)

                # OCR com ajustes
                # PSM 6: Assume um bloco de texto uniforme (melhor para as linhas do ponto)
                # whitelist: Força o Tesseract a procurar apenas números e símbolos de hora
                config = r'--oem 3 --psm 6 -l por -c tessedit_char_whitelist=0123456789: '

                texto = pytesseract.image_to_string(
                    processed_img, config=config)
                horas.append(texto)

            except Exception as e:
                print(f"Erro ao processar imagem {img_path}: {e}")
                horas.append("")

        # Salva o Output
        output_path = r'Output.json'
        with open(output_path, 'w', encoding="utf-8") as f:
            json.dump(horas, f, ensure_ascii=False, indent=2)
