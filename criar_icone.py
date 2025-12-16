"""
Cria ícone para o aplicativo de Controle de Chapas
"""
from PIL import Image, ImageDraw, ImageFont

# Criar imagem 256x256 com fundo escuro
img = Image.new('RGB', (256, 256), color='#1a1d2e')
draw = ImageDraw.Draw(img)

# Desenhar retângulo representando uma chapa
draw.rectangle([40, 60, 216, 196], fill='#00d4ff', outline='#00ff88', width=4)

# Desenhar texto "MDF"
try:
    font = ImageFont.truetype("arial.ttf", 60)
except:
    font = ImageFont.load_default()

text = "MDF"
bbox = draw.textbbox((0, 0), text, font=font)
text_width = bbox[2] - bbox[0]
text_height = bbox[3] - bbox[1]
x = (256 - text_width) // 2
y = (256 - text_height) // 2 - 10

draw.text((x, y), text, fill='#ffffff', font=font)

# Salvar como PNG e ICO
img.save('icone.png')
img.save('icone.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])

print("✓ Ícone criado com sucesso!")
print("  - icone.png")
print("  - icone.ico")
