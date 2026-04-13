import pygame
from pygame.locals import *
from OpenGL.GL import *
import math
import random

# --- CONFIGURAÇÕES DA TELA ---
LARGURA = 800
ALTURA = 600

# --- VARIÁVEIS DO JOGO ---
bola = {'x': LARGURA//2, 'y': ALTURA//2, 'raio': 10, 'vel': 5, 'vel_base': 5}
placar = [0, 0] # [Esquerda, Direita]

# Jogadores 
jogadores = [
    {'x': 200, 'y': 150, 'vel': 2},
    {'x': 600, 'y': 450, 'vel': 2},
    {'x': 200, 'y': 450, 'vel': 2},
    {'x': 600, 'y': 150, 'vel': 2}
]

# plus de  velocidade
item = {'x': 400, 'y': 100, 'ativo': True, 'tamanho': 15}

# Torcida (Partículas aleatórias)
torcida = [{'x': random.randint(0, LARGURA), 
            'y': random.choice([random.randint(0, 50), random.randint(ALTURA-50, ALTURA)]), 
            'r': random.random(), 'g': random.random(), 'b': random.random()} 
           for _ in range(100)]

def carregar_som():
    pygame.mixer.init()
    try:
        # Requisito (g): Incluir som
        return pygame.mixer.Sound('apito_futebol.wav')
    except:
        print("Aviso: Arquivo 'apito_futebol.wav' não encontrado. O jogo continuará sem som.")
        return None

def desenhar_circulo(x, y, raio, preenchido=True):
    if preenchido:
        glBegin(GL_POLYGON)
    else:
        glBegin(GL_LINE_LOOP)
    for i in range(100):
        theta = 2.0 * math.pi * i / 100
        glVertex2f(x + raio * math.cos(theta), y + raio * math.sin(theta))
    glEnd()

def desenhar_campo():
    #Desenho do Campo
    # Fundo verde
    glColor3f(0.1, 0.5, 0.1)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(LARGURA, 0)
    glVertex2f(LARGURA, ALTURA)
    glVertex2f(0, ALTURA)
    glEnd()

    # Linhas brancas
    glColor3f(1.0, 1.0, 1.0)
    glLineWidth(3)
    
    # Borda
    glBegin(GL_LINE_LOOP)
    glVertex2f(50, 50)
    glVertex2f(LARGURA-50, 50)
    glVertex2f(LARGURA-50, ALTURA-50)
    glVertex2f(50, ALTURA-50)
    glEnd()

    # Linha do meio
    glBegin(GL_LINES)
    glVertex2f(LARGURA//2, 50)
    glVertex2f(LARGURA//2, ALTURA-50)
    glEnd()

    # Círculo central
    desenhar_circulo(LARGURA//2, ALTURA//2, 50, preenchido=False)

    # Gols
    glColor3f(0.8, 0.8, 0.8)
    glBegin(GL_LINE_LOOP)
    glVertex2f(50, ALTURA//2 - 60)
    glVertex2f(10, ALTURA//2 - 60)
    glVertex2f(10, ALTURA//2 + 60)
    glVertex2f(50, ALTURA//2 + 60)
    glEnd()

    glBegin(GL_LINE_LOOP)
    glVertex2f(LARGURA-50, ALTURA//2 - 60)
    glVertex2f(LARGURA-10, ALTURA//2 - 60)
    glVertex2f(LARGURA-10, ALTURA//2 + 60)
    glVertex2f(LARGURA-50, ALTURA//2 + 60)
    glEnd()

def desenhar_entidades():
    # bola
    glColor3f(1.0, 1.0, 1.0) # Branca
    desenhar_circulo(bola['x'], bola['y'], bola['raio'])

    #Jogadores
    for i, jog in enumerate(jogadores):
        if i % 2 == 0:
            glColor3f(1.0, 0.0, 0.0) 
        else:
            glColor3f(0.0, 0.0, 1.0)
            
        desenhar_circulo(jog['x'], jog['y'], 15)

    #Torcida
    glPointSize(4)
    glBegin(GL_POINTS)
    for t in torcida:
        glColor3f(t['r'], t['g'], t['b'])
        glVertex2f(t['x'], t['y'])
    glEnd()

    #(Triângulo Amarelo de velocidade)
    if item['ativo']:
        glColor3f(1.0, 1.0, 0.0)
        glBegin(GL_TRIANGLES)
        glVertex2f(item['x'], item['y'] + item['tamanho'])
        glVertex2f(item['x'] - item['tamanho'], item['y'] - item['tamanho'])
        glVertex2f(item['x'] + item['tamanho'], item['y'] - item['tamanho'])
        glEnd()

def atualizar_logica(teclas, som_gol):
    global placar
    
    # Movimentação da bola pelo teclado
    if teclas[K_LEFT] or teclas[K_a]: bola['x'] -= bola['vel']
    if teclas[K_RIGHT] or teclas[K_d]: bola['x'] += bola['vel']
    if teclas[K_UP] or teclas[K_w]: bola['y'] -= bola['vel']
    if teclas[K_DOWN] or teclas[K_s]: bola['y'] += bola['vel']

    # LIMITES DA BOLA 
    # Se a bola bater nas laterais, ela trava na linha, 
    topo_trave = ALTURA//2 - 60 # 240
    base_trave = ALTURA//2 + 60 # 360

    # Limite na Esquerda
    if bola['x'] < 50 + bola['raio']:
        # Se NÃO estiver na altura do gol, bloqueia o X
        if not (topo_trave < bola['y'] < base_trave):
            bola['x'] = 50 + bola['raio']

    # Limite na Direita
    if bola['x'] > 750 - bola['raio']:
        # Se NÃO estiver na altura do gol, bloqueia o X
        if not (topo_trave < bola['y'] < base_trave):
            bola['x'] = 750 - bola['raio']

    # Limites no Topo e Baixo (Sempre bloqueados)
    if bola['y'] < 50 + bola['raio']: bola['y'] = 50 + bola['raio']
    if bola['y'] > 550 - bola['raio']: bola['y'] = 550 - bola['raio']

    # Requisito (h): IA dos jogadores perseguindo a bola
    for jog in jogadores:
        dx = bola['x'] - jog['x']
        dy = bola['y'] - jog['y']
        distancia = math.hypot(dx, dy)
        if distancia > 0:
            jog['x'] += (dx / distancia) * jog['vel']
            jog['y'] += (dy / distancia) * jog['vel']

        if jog['x'] < 50 + 15: jog['x'] = 50 + 15
        if jog['x'] > 750 - 15: jog['x'] = 750 - 15
        if jog['y'] < 50 + 15: jog['y'] = 50 + 15
        if jog['y'] > 550 - 15: jog['y'] = 550 - 15


    #RESOLUÇÃO DE COLISÃO ENTRE JOGADORES 
    # Isso evita que eles ocupem o mesmo espaço
    raio_colisao = 45 # Distância mínima entre centros (raio 15 + raio 15)
    for i in range(len(jogadores)):
        for j in range(i + 1, len(jogadores)):
            p1 = jogadores[i]
            p2 = jogadores[j]
            dx = p1['x'] - p2['x']
            dy = p1['y'] - p2['y']
            dist = math.hypot(dx, dy)
            
            if dist < raio_colisao:
                # Se colidirem, calcula o quanto devem se afastar
                afastamento = (raio_colisao - dist) / 2
                if dist == 0: dist = 0.1 # Evita divisão por zero
                nx = dx / dist
                ny = dy / dist
                # Empurra cada um para um lado oposto
                p1['x'] += nx * afastamento
                p1['y'] += ny * afastamento
                p2['x'] -= nx * afastamento
                p2['y'] -= ny * afastamento
    # Lógica do Item Criativo (Aumenta velocidade da bola)
    if item['ativo']:
        dist_item = math.hypot(bola['x'] - item['x'], bola['y'] - item['y'])
        if dist_item < (bola['raio'] + item['tamanho']):
            item['ativo'] = False
            bola['vel'] = 10 # Boost de velocidade!

    # Requisito (c): Placar e Reset de Gol
    marcou = False
    if bola['x'] < 50 and (ALTURA//2 - 60 < bola['y'] < ALTURA//2 + 60):
        placar[1] += 1 # Gol da direita
        marcou = True
    elif bola['x'] > LARGURA-50 and (ALTURA//2 - 60 < bola['y'] < ALTURA//2 + 60):
        placar[0] += 1 # Gol da esquerda
        marcou = True

    if marcou:
        if som_gol: som_gol.play()
        bola['x'], bola['y'] = LARGURA//2, ALTURA//2 # Volta pro meio
        bola['vel'] = bola['vel_base'] # Perde o boost
        item['ativo'] = True # Renasce o item
        
        # Simplicidade: Mostramos o placar no título da janela e no console!
        titulo = f"FUTEBOL 2D - Placar: {placar[0]} x {placar[1]}"
        pygame.display.set_caption(titulo)
        print(titulo)

def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("FUTEBOL 2D - Placar: 0 x 0")
    
    # Configuração da projeção 2D do OpenGL (Pixels = Coordenadas)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, LARGURA, ALTURA, 0, -1, 1) # Origem no topo esquerdo
    glMatrixMode(GL_MODELVIEW)

    som_gol = carregar_som()
    clock = pygame.time.Clock()

    rodando = True
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

        teclas = pygame.key.get_pressed()
        atualizar_logica(teclas, som_gol)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        desenhar_campo()
        desenhar_entidades()

        pygame.display.flip()
        clock.tick(60) # 60 FPS cravados

    pygame.quit()

if __name__ == "__main__":
    main()