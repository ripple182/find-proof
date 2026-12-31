from kit import *
ZONE = 'ranger'

def bob():   # Ranger Bob: heavy, tired, friendly. Long coat, wide hat, full grey beard
    c = Creature('ranger-bob', 3.25, 10500, seed=8, near='tilt'); H = 2.98
    J = biped(c, H, hunch=9, shoulder=1.08, spread=9, elbow=22, asym=.02); u = J['u']
    human(c, thin=1.15, tint=(.74, .58, .48), tris=3000, keep=('head', 'neck', 'hand'), face='normal', eyetint=(.35, .3, .25))
    n, h, ch, hp = J['neck'], J['head'], J['chest'], J['hips']; coat = (.36, .37, .25); b = c.part('coat', 'cloth', c.height / 150, 1., k=.05); f = ('fold', .012, 5)
    b.robe([(0, n[1] + .01, n[2] + .03 * u, .075 * u, .085 * u), (0, n[1] + .02, n[2] - .05 * u, .17 * u, .12 * u), (0, ch[1], ch[2] + .05 * u, .212 * u, .17 * u), (0, .0, hp[2] + .06 * u, .21 * u, .185 * u), (0, .01, hp[2] - .12 * u, .23 * u, .19 * u), (0, .02, .95, .25 * u, .20 * u)], ['neck', 'chest', 'spine', 'hips', 'hips'], folds=6, depth=.05, ragged=.02, tint=coat, d=f)
    for s in 'LR':
        b.chain([J['arm.' + s], lerp(J['arm.' + s], J['fore.' + s], .55), J['fore.' + s], lerp(J['fore.' + s], J['hand.' + s], .97)], [.066 * u, .066 * u, .06 * u, .052 * u], ['arm.' + s, 'arm.' + s, 'fore.' + s], tint=coat, d=f)
        b.chain([J['thigh.' + s], J['shin.' + s], J['foot.' + s]], [.10 * u, .075 * u, .07 * u], ['thigh.' + s, 'shin.' + s], tint=(.30, .26, .20), d=f); b.cap(J['foot.' + s] + V(0, .02, .0), J['toe.' + s] + V(0, 0, .03), .062 * u, .055 * u, 'foot.' + s, mat='leather', tint=(.26, .19, .14))
    for x in (1, -1): b.cap(n + V(x * .075 * u, -.03 * u, .02 * u), n + V(x * .055 * u, -.155 * u, -.11 * u), .034 * u, .024 * u, 'chest', tint=(.30, .29, .2), k=.02)   # collar
    b.ell(V(0, -.0, hp[2] + .03 * u), (.236 * u, .212 * u, .022 * u), 'hips', mat='leather', tint=(.28, .19, .13), k=.01)
    hs = J['headsize']; e = np.asarray(J['eyes'], 'f8').reshape(-1, 3).mean(0) if J.get('eyes') is not None else h + V(0, -.1, .5 * hs); m = J['mouth'] if J.get('mouth') is not None else e + V(0, 0, -.35 * hs)
    top = J['top'][2]; cy = h[1] - .02 * u; brim = e[2] + .30 * hs; q = c.part('hat', 'leather', c.height / 190, .5, k=.03); t = (.40, .31, .21)
    q.ell((0, cy, brim), (.215 * u, .225 * u, .011 * u), 'head', rot=(5, 2, 0), tint=t, d=('lump', .012, 4)); q.cap((0, cy + .01, brim + .02 * u), (0, cy + .01, brim + .105 * u), .098 * u, .08 * u, 'head', tint=t, d=('lump', .01, 6)); q.ell((0, cy - .0, brim + .19 * u), (.025 * u, .10 * u, .035 * u), 'head', carve=True, tint=t); q.ell((0, cy + .01, brim + .02 * u), (.103 * u, .104 * u, .013 * u), 'head', tint=(.16, .11, .08), k=.008)
    grey = (.62, .60, .56)
    c.fur('card_hair', ['head', 'neck'], 620, (.10, .24), where=lambda p: (p[:, 2] < m[2] + .10 * hs) & (p[:, 1] < h[1] + .03) & (p[:, 2] > m[2] - .55 * hs) & (np.linalg.norm(p - m, axis=1) > .10 * hs), tint=(.74, .72, .67), droop=1.0, lift=.3, flow=(0, -.25, -1), seg=2)
    c.fur('card_hair', ['head'], 110, (.07, .12), where=lambda p: (np.abs(p[:, 2] - m[2] - .13 * hs) < .05 * hs) & (p[:, 1] < m[1] + .1), tint=grey, droop=.8, lift=.3, flow=(0, -.1, -1), seg=2)
    c.fur('card_hair', ['head'], 120, (.08, .16), where=lambda p: (p[:, 2] < brim - .10) & (p[:, 1] > h[1] - .02) & (p[:, 2] > m[2] - .1 * hs), tint=(.5, .48, .45), droop=.8, lift=.1, flow=(0, .1, -1), seg=2)
    c.anim('near', 4, lambda p: {'arm.R': (-58, 0, -14), 'fore.R': (-88 + 3 * S_(p, 2), 0, 9 * S_(p, 3)), 'hand.R': (-8, 0, 8 * S_(p, 3, .1))}, add=True)
    return c.finish()

LIST = [bob]
