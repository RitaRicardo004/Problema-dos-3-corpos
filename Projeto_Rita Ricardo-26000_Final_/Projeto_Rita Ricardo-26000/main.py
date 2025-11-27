import pygame
from math import sqrt
import matplotlib.pyplot as plt

# ---------------------------------------------
#                 Constantes
# ---------------------------------------------
G = 1
# DETALHE representa a passagem de tempo na equacao dos movimentos
        # X = x0 + v0*tempo + 1/2 * a * tempo^2
        # 0.0001 foi o valor escolhido para dar casas decimais suficientes
        # para nao haverem desvios e tornar a simulacao caotica
        # (quanto mais baixo, melhor)
DETALHE = 0.0001  

# O divisor ESCALA serve unicamente para os corpos caberem na janela
# de visualizacao
ESCALA = 0.01
TAMANHO_JANELA = (800, 800)
CENTRO = (TAMANHO_JANELA[0] // 2, TAMANHO_JANELA[1] // 2)
SOLUCOES = "./Solucoes/sol.txt"

# ---------------------------------------------
#                   Cores
# ---------------------------------------------
PRETO = (20, 20, 20)
AZUL = (0, 0, 255)
VERDE = (0, 200, 0)
CINZA = (169, 169, 169)
VERMELHO = (255, 0, 0)
BRANCO = (200,200,200)

# ---------------------------------------------
#              Definicoes Pygame
# ---------------------------------------------

pygame.init()
screen = pygame.display.set_mode(TAMANHO_JANELA)
pygame.display.set_caption("Problema dos 3 corpos")
clock = pygame.time.Clock()

# ---------------------------------------------
#                Classe Corpo
# ---------------------------------------------
class Corpo:
    def __init__(self, massa, posx, posy, velx, vely, cor):
        self.massa = massa
        self.posx = posx 
        self.posy = posy
        self.vx = velx  
        self.vy = vely
        self.posxl = [] 
        self.posyl = []
        self.vxl = []  
        self.vyl = []
        self.color = cor

    def atualizar_pos_vel(self, ax, ay):
        # DETALHE representa a passagem de tempo na equacao dos movimentos
        # X = x0 + v0*tempo + 1/2 * a * tempo^2
        # 0.0001 foi o valor escolhido para dar casas decimais suficientes
        # para nao haverem desvios e tornar a simulacao caotica
        
        self.posx += self.vx * DETALHE + 0.5 * ax * DETALHE**2
        self.posy += self.vy * DETALHE + 0.5 * ay * DETALHE**2
        self.vx += ax * DETALHE
        self.vy += ay * DETALHE

    def desenhar(self, surface, cdm, camera, trajetoria):
        # O divisor ESCALA serve unicamente para os corpos caberem na janela
        # de visualizacao
        
        # se camera for True, a camera segue o centro de massa dos corpos
        # caso seja False, é a posicao absoluta do mundo (0,0)
        if (camera):
            x = CENTRO[0] + (self.posx - cdm[0]) / ESCALA
            y = CENTRO[1] - (self.posy - cdm[1]) / ESCALA
        else:
            x = CENTRO[0] + (self.posx) / ESCALA
            y = CENTRO[1] - (self.posy) / ESCALA
        raio = 6
        
        self.posxlD = self.posxl[-500:]
        self.posylD = self.posyl[-500:]
        if (trajetoria):
            if len(self.posxl) > 1 and camera:
                points = [(CENTRO[0] + (px - cdm[0]) / ESCALA, CENTRO[1] - (py - cdm[1]) / ESCALA)
                        for px, py in zip(self.posxlD, self.posylD)]
                pygame.draw.lines(surface, self.color, False, points, 3)

            elif len(self.posxl) >1 and not camera:
                points = [(CENTRO[0] + (px) / ESCALA, CENTRO[1] - (py) / ESCALA)
                        for px, py in zip(self.posxlD, self.posylD)]
                pygame.draw.lines(surface, self.color, False, points, 3)
        pygame.draw.circle(surface, self.color, (x, y), raio)


# ---------------------------------------------
#                  Funcoes
# ---------------------------------------------

def forca_gravitica(m1, m2, r):
    return G * m1 * m2 / r**2

def calcular_aceleracao(corpos):
    aceleracoes = []

    for i, corpo1 in enumerate(corpos):
        ax, ay = 0, 0

        for j, corpo2 in enumerate(corpos):

            if i != j:
                dx = corpo2.posx - corpo1.posx
                dy = corpo2.posy - corpo1.posy
                r = sqrt(dx**2 + dy**2)

                if r != 0:
                    F = forca_gravitica(corpo1.massa, corpo2.massa, r)
                    ax += F * dx / r / corpo1.massa
                    ay += F * dy / r / corpo1.massa

        aceleracoes.append((ax, ay))
    return aceleracoes

def calcular_cdm(corpos):
    total_massa = sum(corpo.massa for corpo in corpos)
    x_com = sum(corpo.massa * corpo.posx for corpo in corpos) / total_massa
    y_com = sum(corpo.massa * corpo.posy for corpo in corpos) / total_massa
    return x_com, y_com

def graficos(corpos, t):

    figure, axis = plt.subplots(3,1)
    for i in range(len(corpos)):
        axis[i].plot(t, corpos[i].posxl)
        axis[i].plot(t, corpos[i].posyl)
        plt.xlabel("Tempo")
        plt.ylabel("Posição")

    plt.savefig("pos.png")

    figure, axis = plt.subplots(3,1)
    for i in range(len(corpos)):
        axis[i].plot(t, corpos[i].vxl)
        axis[i].plot(t, corpos[i].vyl)
        plt.xlabel("Tempo")
        plt.ylabel("Posição")

    plt.savefig("vel.png")

def obter_dados():
    solucao = input("Insira uma solucao (e.g., Sol-123): ")

    cores = [VERMELHO, VERDE, AZUL]
    corpos = []
    data = None

    with open(SOLUCOES, 'r') as file:
        data = file.readlines()

    ler = False
    for linha in data:
        if len(corpos) == 3:
            break
        linha = linha.strip()
        
        if linha.startswith("Sol-") and linha == solucao:
            ler = True
        elif linha.startswith("Sol-") and linha != solucao:
            ler = False
        elif ler:
            valores = linha.split()
            corpo = Corpo(
                float(valores[0]), float(valores[1]), 
                float(valores[2]), float(valores[3]), 
                float(valores[4]), cores[len(corpos)]
            )
            print(cores[len(corpos)])
            corpos.append(corpo)

    return corpos


def main():
    velocidade = 100
    trajetoria = True
    camera = True
    corpos = obter_dados()
    font = pygame.font.Font(None, 36) 

    t = []
    run = True
    while run:
        if velocidade == 0:
            velocidade =1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and velocidade <= 10000:
                    velocidade = velocidade * 10
                elif event.key == pygame.K_DOWN:
                    velocidade = velocidade // 10
                elif event.key == pygame.K_t: # desliga trajetorias
                    trajetoria = not trajetoria
                elif event.key == pygame.K_c: # desliga camera
                    camera = not camera

        screen.fill(PRETO)

        for _ in range(velocidade):
            aceleracoes = calcular_aceleracao(corpos)
            for corpo, (ax, ay) in zip(corpos, aceleracoes):
                corpo.atualizar_pos_vel(ax, ay)

        for corpo in corpos:
            corpo.posxl.append(corpo.posx)
            corpo.posyl.append(corpo.posy)
            corpo.vxl.append(corpo.vx)
            corpo.vyl.append(corpo.vy)

        if len(t) != 0:
            t.append(t[-1] + DETALHE)
        else:
            t.append(0)

        cdm = calcular_cdm(corpos)

        for corpo in corpos:
            corpo.desenhar(screen, cdm, camera, trajetoria)
        
        speed_text = font.render(f"Speed: {velocidade}", True, BRANCO)
        screen.blit(speed_text, (10, 10)) 

        pygame.display.flip()
        clock.tick(60)

    graficos(corpos, t)

main()