import pygame
import math
import random
from pathlib import Path
import os
import numpy as np

pygame.init()

GREY = (150, 150, 150)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
PINK = (240, 0, 230)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)
MAXFPS = 240
CURFPS = None

timedt = None

scrWight, scrHeight = 1120, 630

screen = pygame.display.set_mode((scrWight, scrHeight), pygame.RESIZABLE)

font = pygame.font.Font(None, 36)
fpsdisplaycnt = 0
displayfps = 0


def checkinline(X, A, B):
    return dis(A[0], A[1], X[0], X[1]) + dis(X[0], X[1], B[0], B[1]) == dis(
        A[0], A[1], B[0], B[1]
    )


def intersect(A, B, C, D):
    def ccw(P, Q, R):
        val = (Q[0] - P[0]) * (R[1] - P[1]) - (Q[1] - P[1]) * (R[0] - P[0])
        if val > 0:
            return 1
        if val < 0:
            return -1
        return 0

    if ccw(A, B, C) != ccw(A, B, D) and ccw(C, D, A) != ccw(C, D, B):
        return True

    return False


def giao_diem_2_doan_thang(A, B, C, D):
    if (B[0] != A[0]) and (D[0] != C[0]):
        a1 = (B[1] - A[1]) / (B[0] - A[0])
        b1 = A[1] - a1 * A[0]
        a2 = (D[1] - C[1]) / (D[0] - C[0])
        b2 = C[1] - a2 * C[0]
        x = (b2 - b1) / (a1 - a2)
        y = a1 * x + b1
        return x, y
    else:
        return None, None


def rand(l, r):
    return random.randint(l, r)


def dis(x1, y1, x2, y2):
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


class Shop:
    def __init__(self):
        self.hitbox = [0, 0, 0, 0]

    def update(self):
        self.hitbox = [
            scrWight * 12.5 / 100,
            scrHeight * 12.5 / 100,
            scrWight * 75 / 100,
            scrHeight * 75 / 100,
        ]

    def display(self):
        pygame.draw.rect(screen, YELLOW, self.hitbox)


shop = Shop()


class Map:
    def __init__(self):
        # self.image = pygame.image.load("map.png").convert_alpha()
        self.canh = 2000
        self.dinh = [
            [0 - self.canh / 2, 0 - self.canh / 2],
            [0 - self.canh / 2, self.canh - self.canh / 2],
            [self.canh - self.canh / 2, self.canh - self.canh / 2],
            [self.canh - self.canh / 2, 0 - self.canh / 2],
        ]
        self.pos = (0, scrHeight)

    def display(self):
        # screen.blit(self.image, world_to_screen(self.pos[0], self.pos[1]))
        pygame.draw.line(
            screen,
            RED,
            world_to_screen(self.dinh[0][0], self.dinh[0][1]),
            world_to_screen(self.dinh[1][0], self.dinh[1][1]),
        )
        pygame.draw.line(
            screen,
            RED,
            world_to_screen(self.dinh[2][0], self.dinh[2][1]),
            world_to_screen(self.dinh[1][0], self.dinh[1][1]),
        )
        pygame.draw.line(
            screen,
            RED,
            world_to_screen(self.dinh[2][0], self.dinh[2][1]),
            world_to_screen(self.dinh[3][0], self.dinh[3][1]),
        )
        pygame.draw.line(
            screen,
            RED,
            world_to_screen(self.dinh[0][0], self.dinh[0][1]),
            world_to_screen(self.dinh[3][0], self.dinh[3][1]),
        )


class Camera:
    def __init__(self):
        self.pos = [0, 0]


def world_to_screen(x, y):
    dx = x - camera.pos[0]
    dy = y - camera.pos[1]
    sx = scrWight // 2 + dx
    sy = scrHeight // 2 - dy
    return sx, sy


def cal_1step(x, y, dir, speed):
    return x + math.cos(dir) * speed, y + math.sin(dir) * speed


camera = Camera()


def isColliding_rect(A, B):
    return (
        A[0] <= B[0] + B[2]
        and A[0] + A[2] > B[0]
        and A[1] < B[1] + B[3]
        and A[1] + A[3] > B[1]
    )


def isColliding_circle(A, B):
    return dis(A[0], A[1], B[0], B[1]) <= A[2] + B[2]


class Enemy:
    Animationlist = []

    def __init__(self, x, y, mspeed):
        self.hitbox = [x, y, 25]
        self.maxhealth = 10
        self.health = self.maxhealth
        self.maxspeed = mspeed
        self.curspeed = 0
        self.target = (player.hitbox[0], player.hitbox[1])
        self.dir = 0
        self.damage = 10
        self.AtackCooldown = 1
        self.image = None
        self.type = 0
        self.kill = False
        self.AtackCooldownCnt = 0
        self.pretime = 0
        self.curcnt = 0
        self.anitype = 1
        self.flip = False

    def control(self):
        if self.hitbox[0] != self.target[0] or self.hitbox[1] != self.target[1]:
            if (
                dis(self.target[0], self.target[1], self.hitbox[0], self.hitbox[1])
                <= self.curspeed * timedt
            ):
                self.hitbox[0] = self.target[0]
                self.hitbox[1] = self.target[1]
            else:
                tmp = (self.target[0] - self.hitbox[0], self.target[1] - self.hitbox[1])
                self.dir = math.atan2(tmp[1], tmp[0])
                self.dir = (self.dir + 2 * math.pi) % (2 * math.pi)
                self.curspeed = self.maxspeed
                self.move()

    def Animation(self):
        curtime = pygame.time.get_ticks()
        tmp = 50
        if curtime - self.pretime >= tmp:
            self.curcnt = (self.curcnt + 1) % self.Animationlist[self.anitype].count
            self.pretime = curtime
        self.image = pygame.image.load(
            f"Animation/enemy/{self.type}/{self.anitype}/{self.curcnt}.png"
        ).convert_alpha()
        if self.dir > math.pi / 2 and self.dir < math.pi * 3 / 2:
            self.flip = True
        if self.dir < math.pi / 2 or self.dir > math.pi * 3 / 2:
            self.flip = False
        if self.flip:
            self.image = pygame.transform.flip(self.image, True, False)

    def move(self):
        self.hitbox[0], self.hitbox[1] = cal_1step(
            self.hitbox[0], self.hitbox[1], self.dir, self.curspeed * timedt
        )

    def display(self):
        wight, height = self.image.get_size()
        screen.blit(
            self.image,
            world_to_screen(self.hitbox[0] - wight / 2, self.hitbox[1] + height / 2),
        )
        # pygame.draw.circle(
        #     screen,
        #     RED,
        #     world_to_screen(self.hitbox[0], self.hitbox[1]),
        #     self.hitbox[2],
        # )

    def update(self):
        self.Animation()
        self.target = (player.hitbox[0], player.hitbox[1])
        if self.health <= 0:
            self.kill = True

    def DealDamageProcess(self):
        if isColliding_circle(self.hitbox, player.hitbox):
            self.DealDamage(player)

    def DealDamage(self, target):
        curtime = pygame.time.get_ticks() / 1000
        if curtime - self.AtackCooldownCnt >= self.AtackCooldown:
            target.TakeDamage(self.damage)
            self.AtackCooldownCnt = curtime

    def TakeDame(self, dame):
        self.health -= dame


class Ghost(Enemy):
    def __init__(self, x, y, mspeed):
        super().__init__(x, y, mspeed)
        self.image = None
        self.hitbox[2] = 40
        self.Animationlist = [
            Animationtype(
                "0", len(list(Path(f"Animation/enemy/{self.type}/0").glob("*.png")))
            ),
            Animationtype(
                "1", len(list(Path(f"Animation/enemy/{self.type}/1").glob("*.png")))
            ),
        ]


class Enemyfactory:
    Typelist = {"0": Ghost}

    def __init__(self):
        pass

    def CreateBullet(self, type, x, y, dame):
        return self.Typelist[type](x, y, dame)


enemyfactory = Enemyfactory()


enemys = []

Desktopsize = (0, 0)


def Gameupdate():
    global scrWight, scrHeight, fullscreen, walls, Desktopsize
    # walls = [
    #     Wall(-map.canh / 2 - 500, map.canh / 2, 500, map.canh),
    #     Wall(-map.canh / 2 + map.canh, map.canh / 2, 500, map.canh),
    # ]
    shop.update()
    tmp = pygame.display.Info()
    Desktopsize = (tmp.current_w, tmp.current_h)
    if not fullscreen:
        scrWight, scrHeight = screen.get_size()


class Weapon:
    def __init__(self, x, y):
        self.dame = 10
        self.image = None
        self.baseimage = None
        self.type = 0
        self.dir = 0
        self.hitbox = [x, y, 10]
        self.posx, self.posy = x, y
        self.hitboxcolor = PINK
        self.cooldown = None
        self.timelasthit = 0

    def Display(self):
        oldrect = self.image.get_rect().center
        image2 = pygame.transform.rotate(self.image, math.degrees(self.dir))
        image2.get_rect(center=oldrect)
        wight, height = image2.get_size()
        screen.blit(
            image2, world_to_screen(self.posx - wight / 2, self.posy + height / 2 - 8)
        )
        tmp = image2.get_rect(center=(300, 300))
        # pygame.draw.rect(screen, RED, tmp)
        # pygame.draw.circle(screen, RED, world_to_screen(self.posx, self.posy), 2)

    def Use(self):
        curtime = pygame.time.get_ticks()
        if curtime - self.timelasthit >= self.cooldown * 1000:
            bullets.append(
                Bulletfactory.CreateBullet("0", self.posx, self.posy, self.dame)
            )
            self.timelasthit = curtime

    def Update(self, x, y):
        self.posx, self.posy = x, y
        self.hitbox[0], self.hitbox[1] = x, y
        mousex, mousey = pygame.mouse.get_pos()
        scrposx, scrposy = world_to_screen(self.posx, self.posy)
        mousey *= -1
        scrposy *= -1
        tmp = (mousex - scrposx, mousey - scrposy)
        self.dir = math.atan2(tmp[1], tmp[0])
        self.dir = (self.dir + 2 * math.pi) % (2 * math.pi)
        if (self.dir >= 0 and self.dir <= math.pi / 2) or (self.dir >= 3 / 2 * math.pi):
            self.image = self.baseimage
        else:
            self.image = pygame.transform.flip(self.baseimage, False, True)


class pistol(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.image = pygame.image.load("icon/gun_pistol.png").convert_alpha()
        self.baseimage = self.image
        self.dame = 5
        self.cooldown = 0.5


class Bullet:
    def __init__(self, type, x, y, dame):
        self.Dame = dame
        self.image = None
        self.type = type
        self.hitbox = [x, y, 10]
        self.speed = 3000
        self.dir = 0
        self.range = 700
        self.target = (0, 0)
        self.hitboxcolor = GREEN
        self.kill = False
        self.caldir()
        self.caltarget()

    def caldir(self):
        mousex, mousey = pygame.mouse.get_pos()
        scrposx, scrposy = world_to_screen(self.hitbox[0], self.hitbox[1])
        mousey *= -1
        scrposy *= -1
        tmp = (mousex - scrposx, mousey - scrposy)
        self.dir = math.atan2(tmp[1], tmp[0])
        self.dir = (self.dir + 2 * math.pi) % (2 * math.pi)

    def caltarget(self):
        self.target = cal_1step(self.hitbox[0], self.hitbox[1], self.dir, self.range)

    def process(self):
        self.move()
        if self.hitbox[0] == self.target[0] and self.hitbox[1] == self.target[1]:
            self.kill = True

    def move(self):
        npos = cal_1step(self.hitbox[0], self.hitbox[1], self.dir, self.speed * timedt)
        if dis(self.hitbox[0], self.hitbox[1], npos[0], npos[1]) >= dis(
            self.hitbox[0], self.hitbox[1], self.target[0], self.target[1]
        ):
            self.hitbox[0], self.hitbox[1] = self.target
        else:
            self.hitbox[0], self.hitbox[1] = npos

    def Display(self):
        tmp = world_to_screen(self.hitbox[0], self.hitbox[1])
        pygame.draw.circle(screen, self.hitboxcolor, (tmp[0], tmp[1]), self.hitbox[2])

    def vacham(self, o):
        if isColliding_circle(self.hitbox, o):
            self.kill = True
            return True
        else:
            return False


class NorBullet(Bullet):
    def __init__(self, x, y, dame):
        super().__init__(self, x, y, dame)
        self.speed = 3500
        self.hitboxcolor = WHITE


class BulletFactory:
    Typelist = {"0": NorBullet}

    def __init__(self):
        pass

    def CreateBullet(self, type, x, y, dame):
        return self.Typelist[type](x, y, dame)


Bulletfactory = BulletFactory()


class PlayerArm:
    def __init__(self, x, y):
        self.posx, self.posy = x, y
        self.HasWeapon = False
        self.WeaponType = 0

    def update(self, x, y):
        self.posx, self.posy = x, y

    def Display(self):
        pass


class Animationtype:
    def __init__(self, type, cnt):
        self.type = type
        self.count = cnt


class Player:

    WeaponList = [pistol(0, 0), pistol(0, 0)]
    ArmD = [(50, 0), (-50, 0)]

    def __init__(self, x, y):
        self.ArmSlot = [
            PlayerArm(x + 30, y),
            PlayerArm(x - 30, y),
        ]
        self.hitbox = [x, y, 25]
        self.hitbox[0] = x
        self.hitbox[1] = y
        self.posx, self.posy = x, y
        self.image = pygame.image.load("Animation/player/0/0.png").convert_alpha()
        self.maxspeed = 400
        self.curspeed = 0
        self.dir = 0
        self.maxheath = 1000
        self.curhealth = 1000
        self.curani = 1
        self.curcnt = 0
        self.pretime = 0
        self.flip = False

    Animationtypes = [
        Animationtype("0", len(list(Path("Animation/player/0").glob("*.png")))),
        Animationtype("1", len(list(Path("Animation/player/1").glob("*.png")))),
    ]

    def Animation(self):
        curtime = pygame.time.get_ticks()
        tmp = 100
        if curtime - self.pretime >= tmp:
            self.curcnt = (self.curcnt + 1) % self.Animationtypes[self.curani].count
            self.pretime = curtime
        if self.curcnt < self.Animationtypes[self.curani].count:
            self.image = pygame.image.load(
                f"Animation/player/{self.curani}/{self.curcnt}.png"
            ).convert_alpha()
        if self.dir > math.pi / 2 and self.dir < math.pi * 3 / 2:
            self.flip = True
        if self.dir < math.pi / 2 or self.dir > math.pi * 3 / 2:
            self.flip = False
        if self.flip:
            self.image = pygame.transform.flip(self.image, True, False)

    def display(self):
        imgwight, imgheight = self.image.get_size()
        screen.blit(
            self.image,
            world_to_screen(self.posx - imgwight / 2, self.posy + imgheight / 2),
        )

    def control(self):
        keys = pygame.key.get_pressed()
        mousepress = pygame.mouse.get_pressed()
        if mousepress[0]:
            for w in self.WeaponList:
                w.Use()
        dirs = []
        if keys[pygame.K_w]:
            dirs.append((0, self.maxspeed))
        if keys[pygame.K_s]:
            dirs.append((0, -self.maxspeed))
        if keys[pygame.K_a]:
            dirs.append((-self.maxspeed, 0))
        if keys[pygame.K_d]:
            dirs.append((self.maxspeed, 0))
        tmpx, tmpy = 0, 0
        tmpdir = 0
        for dir in dirs:
            tmpx += dir[0]
            tmpy += dir[1]
            tmp = math.atan2(tmpy, tmpx)
            tmpdir = (tmp + 2 * math.pi) % (2 * math.pi)
            self.curspeed = math.sqrt(tmpx**2 + tmpy**2)
        if len(dirs) != 0:
            if self.curspeed != 0:
                self.dir = tmpdir
                self.move()
        else:
            self.curspeed = 0
        self.Update()

    def Update(self):
        self.hitbox[0], self.hitbox[1] = self.posx, self.posy
        for i in range(0, len(self.ArmSlot)):
            self.ArmSlot[i].update(
                self.posx + self.ArmD[i][0], self.posy + self.ArmD[i][1]
            )
        if self.curspeed == 0:
            self.curani = 0
        else:
            self.curani = 1
        for i in range(0, len(self.WeaponList)):
            self.WeaponList[i].Update(self.ArmSlot[i].posx, self.ArmSlot[i].posy)
        self.Animation()
        pass

    def move(self):
        def checkinrect(X, rect):
            return (
                X[0] > rect[0]
                and X[0] < rect[0] + rect[2]
                and X[1] < rect[1]
                and X[1] > rect[1] - rect[3]
            )

        nx, ny = cal_1step(self.posx, self.posy, self.dir, self.maxspeed * timedt)
        checkx = False
        checky = False
        for w in walls:
            if checkinrect((self.posx, ny), w.hitbox):
                checky = True
            if checkinrect((nx, self.posy), w.hitbox):
                checkx = True
        if not checkx:
            self.posx = nx
        if not checky:
            self.posy = ny

    def health_process(self):
        pass

    def TakeDamage(self, dame):
        self.curhealth -= dame

    def health_display(self):
        pygame.draw.rect(screen, BLACK, (10, 10, 180, 35))
        pygame.draw.rect(
            screen, RED, (14, 14, self.curhealth / self.maxheath * 172, 27)
        )


map = Map()

player = Player(0, 0)


class Wall:
    def __init__(self, x, y, w, h):
        self.hitbox = [x, y, w, h]

    def Draw(self):
        npos = world_to_screen(self.hitbox[0], self.hitbox[1])
        pygame.draw.rect(
            screen, YELLOW, (npos[0], npos[1], self.hitbox[2], self.hitbox[3])
        )


def Display():
    global fpsdisplaycnt, displayfps
    fpsdisplaycnt += timedt
    text = font.render(str(int(displayfps)), True, WHITE)
    if fpsdisplaycnt >= 0.5:
        displayfps = CURFPS
        fpsdisplaycnt = 0
        text = font.render(str(int(displayfps)), True, WHITE)

    screen.fill(GREY)
    map.display()
    for e in enemys:
        e.display()
    for w in walls:
        w.Draw()
    player.display()
    for a in player.ArmSlot:
        a.Display()
    for e in bullets:
        e.Display()
    for w in player.WeaponList:
        w.Display()
    screen.blit(text, (300, 0))
    player.health_display()
    if Inshop:
        shop.display()


walls = [
    Wall(-map.canh / 2 - 500, map.canh / 2, 500, map.canh),
    Wall(-map.canh / 2 + map.canh, map.canh / 2, 500, map.canh),
    Wall(-map.canh / 2, map.canh / 2 + 500, map.canh, 500),
    Wall(-map.canh / 2, map.canh / 2 - map.canh, map.canh, 500),
]

Inshop = False


def Enemy_process():
    global enemys
    nlist = []
    for e in enemys:
        if e.kill == False:
            nlist.append(e)
    enemys = nlist
    for e in enemys:
        e.DealDamageProcess()
        e.update()
        e.control()


def Player_process():
    player.Update()
    player.control()
    player.health_process()


def Weapon_process():
    global bullets
    nlist = []

    for e in bullets:
        if e.kill == False:
            nlist.append(e)
    bullets = nlist
    for b in bullets:
        b.process()
        for e in enemys:
            if b.vacham(e.hitbox):
                e.TakeDame(b.Dame)


def logic_process():
    Player_process()
    Weapon_process()
    Enemy_process()
    camera.pos = player.posx, player.posy


fullscreen = False

bullets = []

gamerunning = True
clock = pygame.time.Clock()


def Debug():
    pygame.draw.line(screen, WHITE, (scrWight / 2, 0), (scrWight / 2, scrHeight), 1)
    pygame.draw.line(screen, WHITE, (0, scrHeight / 2), (scrWight, scrHeight / 2), 1)


while gamerunning:
    timedt = clock.tick(MAXFPS) / 1000
    CURFPS = clock.get_fps()

    Gameupdate()
    logic_process()
    Display()
    # Debug()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            gamerunning = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                enemys.append(Ghost(rand(1, 1000), rand(1, 1000), 50))
            if event.key == pygame.K_ESCAPE:
                gamerunning = False
            if event.key == pygame.K_f:
                Inshop = not Inshop
            if event.key == pygame.K_F11:
                fullscreen = not fullscreen
                if fullscreen:
                    os.environ["SDL_VIDEO_WINDOW_POS"] = "0,0"
                    screen = pygame.display.set_mode(Desktopsize, pygame.NOFRAME)
                else:
                    screen = pygame.display.set_mode(
                        (scrWight, scrHeight), pygame.RESIZABLE
                    )
                    os.environ["SDL_VIDEO_WINDOW_POS"] = "300,300"

    pygame.display.flip()
pygame.quit()
