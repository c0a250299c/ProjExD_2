import os
import random
import time
import sys
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA ={pg.K_UP:(0, -5),pg.K_DOWN:(0, +5),pg.K_LEFT:(-5, 0),pg.K_RIGHT:(+5, 0)}  # 練習1
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct:pg.Rect) -> tuple[bool,bool]:
    """
    引数:こうかとん Rect or 爆弾Rect(Surfaceじゃないよ)
    戻り値:タプル(横方向判定結果，縦方向判定結果)
    画面内ならtrue 画面外ならFalse
    """
    yoko, tate = True,True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみだし判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみだし判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:  # 課題1: ゲームオーバー画面を表示する関数
    """
        引数:screen
        戻り値:なし
        ゲームオーバーの画面
    """
    black_img = pg.Surface((WIDTH, HEIGHT))  # 課題1: ブラックアウト用の空Surfaceを作成
    pg.draw.rect(black_img, (0, 0, 0), (0, 0,WIDTH,HEIGHT))  # 課題1: 黒い矩形を描画
    black_img.set_alpha(200)  # 課題1: 半透明に設定
    fonto = pg.font.Font(None, 80)  # 課題1: フォントの設定
    txt = fonto.render("Game Over",True, (255, 255, 255))  # 課題1: 文字列Surfaceの作成
    black_img.blit(txt, [400,300 ])  # 課題1: 文字列を黒いSurfaceに貼り付け
    kouka_img = pg.image.load("fig/8.png")  # 課題1: 泣いているこうかとん画像の読み込み
    black_img.blit(kouka_img,[350, 300])  # 課題1: 左側のこうかとんを貼り付け
    black_img.blit(kouka_img,[710, 300])  # 課題1: 右側のこうかとんを貼り付け
    screen.blit(black_img,(0,0))  # 課題1: 画面にブラックアウトSurfaceを貼り付け
    pg.display.update()  # 課題1: 画面を更新して表示
    time.sleep(5)  # 課題1: 5秒間停止


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:  # 課題2: 拡大爆弾Surfaceリストと加速度リストを準備する関数
    """
        引数:なし
        戻り値:拡大爆弾Surfaceのリストと加速度リストのタプル
        """
    bb_imgs=[]  # 課題2: 拡大爆弾Surfaceを格納する空リスト
    for r in range(1, 11):  # 課題2: 10段階のサイズでループ
        bb_img = pg.Surface((20*r, 20*r))  # 課題2: rに応じたサイズの空Surfaceを作成
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)  # 課題2: 赤い円を描画
        bb_img.set_colorkey((0, 0, 0))  # 課題2: 黒い余白を透過設定
        bb_imgs.append(bb_img)  # 課題2: リストに爆弾Surfaceを追加
    bb_accs = [a for a in range(1, 11)]  # 課題2: 1〜10の加速度リストを作成
    return bb_imgs, bb_accs  # 課題2: 2つのリストのタプルを返す


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
        引数:なし
        戻り値: kk_dict 辞書
        移動によっての画像の変更
     """
    kk_img = pg.image.load("fig/3.png")  # 課題3: 左向きの元画像を読み込み
    kk_img_2 = pg.transform.flip(kk_img, True, False)  # 課題3: 左右反転した右向き画像を作成

    kk_dict = {
    ( 0, 0): pg.transform.rotozoom(kk_img,0,1.0), # キー押下がない場合
    (+5, 0): pg.transform.rotozoom(kk_img_2,0,1.0), # 右
    (+5,-5): pg.transform.rotozoom(kk_img_2,45,1.0), # 右上
    ( 0,-5): pg.transform.rotozoom(kk_img_2,90,1.0), # 上
    ( -5,-5): pg.transform.rotozoom(kk_img,-45,1.0), # 左上
    ( -5,0): pg.transform.rotozoom(kk_img,0,1.0), # 左
    ( -5,+5): pg.transform.rotozoom(kk_img,45,1.0), # 左下
    ( 0,+5): pg.transform.rotozoom(kk_img_2,-90,1.0), # 下
    ( +5,+5): pg.transform.rotozoom(kk_img_2,-45,1.0), # 右下
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))  # 空のSurfaceの作成
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円の描画
    bb_img.set_colorkey((0, 0, 0))
    bb_rct = bb_img.get_rect() # 爆弾Rectの取得
    bb_rct.centerx = random.randint(0,WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0,HEIGHT) # 爆弾の初期縦座標
    vx, vy = +5 , +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    bb_imgs, bb_accs=init_bb_imgs()  # 課題2: 拡大爆弾リストと加速度リストを取得
    kk_imgs = get_kk_imgs()
    while True:
        avx = vx*bb_accs[min(tmr//500, 9)]  # 課題2: 時間経過に応じた横方向の加速速度を計算
        avy = vy * bb_accs[min(tmr//500, 9)]  # 課題2: 時間経過に応じた縦方向の加速速度を計算
        bb_img = bb_imgs[min(tmr//500, 9)]  # 課題2: 時間経過に応じたサイズの爆弾Surfaceに切り替え
        bb_rct.height = bb_img.get_rect().height  # 課題2: 爆弾Rectの高さを更新
        bb_rct.width = bb_img.get_rect().width  # 課題2: 爆弾Rectの幅を更新

        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct): #こうかとんと爆弾がぶつかってたら
            gameover(screen)  # 課題1: ゲームオーバー画面の呼び出し
            print("ゲームオーバー")
            return  # ゲームオーバー
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for  key , mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横移動量
                sum_mv[1] += mv[1]  # 縦移動量
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True,True):  # 横か縦がはみ出てたたら
            kk_rct.move_ip(-sum_mv[0],-sum_mv[1]) # 更新前の位置に戻す
        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(avx, avy)  # 爆弾の移動（課題2: 加速後の速度avx, avyを使用）
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横にはみ出ていたら
            vx *= -1
        if not tate:  # 縦にはみ出ていたら
            vy *= -1
        screen.blit(bb_img, bb_rct)  # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()