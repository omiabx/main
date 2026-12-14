"""Full-video timeline after the cold open."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/071514733516/scratchpad/tools')
from engine import *
import kit as K
import sfx as S

TAG = {
    'karensbaby': "KAREN'S BABY · 2019", 'ruleofdumb': 'RULE OF DUMB · 2007', 'patrickgame': 'PATRICK! THE GAME · 2015',
    'krustylove': 'KRUSTY LOVE · 2002', 'musclebob': 'MUSCLEBOB BUFFPANTS · 1999',
    'algae': "THE ALGAE'S ALWAYS GREENER · 2002", 'marriedmoney': 'MARRIED TO MONEY · 2016',
    'enemyinlaw': 'ENEMY IN-LAW · 2005', 'onecoarse': 'ONE COARSE MEAL · 2010', 'dunces': 'DUNCES AND DRAGONS · 2006',
    'singlecell': 'SINGLE CELL ANNIVERSARY · 2009', 'witch_cc': 'WHICH WITCH IS WHICH? · 2023',
    'krustybucket': 'THE KRUSTY BUCKET · 2019', 'sheldon_cc': 'SHELDON SQUAREPANTS · 2024',
}

C_SQ = (205, 160, 30)
C_STAR = (214, 96, 130)
C_KR = (200, 55, 45)
C_PL = (63, 140, 74)
C_KA = (61, 111, 181)
C_CHIP = (196, 86, 150)
C_GR = (120, 128, 145)
C_UNK = (90, 90, 90)
C_PUFF = (79, 134, 198)
C_PUR = (118, 82, 160)
C_ROY = (176, 132, 40)
RED = (214, 40, 48)
CC = dict(z=(1.34, 1.4), cy=212)  # crops burned-in captions off muted footage


def bx(key, name, species, color, x, y, at, s=1.0, unknown=False):
    return dict(key=key, name=name, species=species, color=color, x=x, y=y, at=at, s=s, unknown=unknown)


def hw(s):
    return 182 * s


def hh(s):
    return 242 * s


def couple_lines(lx, rx, ty, s, at, child_y=None, cx=None, at_child=None, dashed=False):
    L = [((lx + hw(s), ty), (rx - hw(s), ty), at, dashed)]
    if child_y is not None:
        cx = (lx + rx) / 2 if cx is None else cx
        L.append((((lx + rx) / 2, ty), ((lx + rx) / 2, child_y - hh(s) - 8), at_child, False))
    return L


def CLIP(ep, t0, t1, tag=False, cut='shutter', **kw):
    return ClipBlock(ep, t0, t1, tag=TAG[ep] if tag else None, cut=cut, **kw)


def CH(part, title, sub=None):
    return SilBlock(2.1, [(0, Chapter(part, title, sub))], label=title)


BOARD_ENTRIES = []


def BOARD(row, key, label, extra=None):
    prev = [(r, k, l, None) for r, k, l in BOARD_ENTRIES]
    BOARD_ENTRIES.append((row, key, label))
    return SilBlock(2.4, [(0, Board(prev + [(row, key, label, 0.45)]))])


def tl():
    B = []
    # ------------------------------------------------------------ ground rules
    B.append(VOBlock('vo2', 'Quick Ground Rules', 'when I say never, I checked', label='How the tiers work', shots=[
        (0, Card(title='GROUND RULES', cut='flash', items=[
            ('type', '1. Shown or said in an episode = counts', 70, 168, 48, A('A family only counts'), A('out loud', end=True), 'type', K.INK),
            ('type', '2. From a book or the internet = flagged', 70, 292, 48, A('If something comes from'), A('flag it on screen', end=True), 'type', K.INK),
            ('type', '3. D tier = checks out', 70, 416, 48, A('The tiers go up'), A('basically checks out', end=True), 'type', K.INK),
            ('type', '   S tier = biologically impossible', 70, 478, 48, A('and S -tier'), A('biologically possible', end=True), 'type', (150, 40, 45)),
        ])),
        (A('And I searched all'), Counter(1144, 'SPONGEBOB TRANSCRIPTS SEARCHED', A('1144 transcripts'), A('on the SpongeBob wiki', end=True),
                                          stamp=('CHECKED', A('I checked')))),
    ], pad_out=0.45))

    # ------------------------------------------------------------ D tier
    B.append(CH('D TIER', 'THE SQUAREPANTSES', 'and Squidward'))
    s = 1.1 / 1.1
    B.append(VOBlock('vo2', 'Down in D -tier', 'correct people about it', shots=[
        (0, Tree(header='THE SQUAREPANTS FAMILY', boxes=[
            bx('spongebob', 'SPONGEBOB', 'sponge', C_SQ, 960, 800, A('SpongeBob is a sponge')),
            bx('margaret', 'MARGARET', 'sponge', C_SQ, 560, 335, A('both of his parents')),
            bx('harold', 'HAROLD', 'sponge', C_SQ, 1360, 335, A('both of his parents', 0.25)),
        ], lines=couple_lines(560, 1360, 335, 1.0, A('both of his parents', 0.5), 800, at_child=A('both of his parents', 0.7)),
            stamps=[('100% SPONGE', 1500, 820, A("That's the whole entry"), -8, 100, None)],
            notes=[('(for now)', 1530, 960, A('it changes'), -4, 56, RED)])),
        (A('Squidward goes here too'), Tree(boxes=[bx('squidward', 'SQUIDWARD', 'squid?', C_PUFF, 960, 540, 0.15)],
                                             notes=[('*', 1190, 330, A('one asterisk'), 0, 160, RED)])),
        (A("He's named after a squid"), Footage('patrickgame', end_at=482.84, tag=TAG['patrickgame'], z=(1.0, 1.06))),
    ]))
    B.append(CLIP('patrickgame', 482.84, 483.75, cut=None, pad=0.1))
    B.append(VOBlock('vo2', 'An octopus named Squidward', 'Hold on to the name Squidina', shots=[
        (0, Tree(boxes=[
            bx('squidward', 'SQUIDWARD', 'octopus', C_PUFF, 640, 540, 0.1),
            bx('squidina', 'SQUIDINA', 'squid', C_PUR, 1280, 540, A('the actual squid')),
        ], lines=[((640 + 190, 540), (1280 - 190, 540), A('the actual squid', 0.3), True)],
            stamps=[('MISNAMED', 640, 840, A('weirdest thing'), -9, 90, None),
                    ('NOT RELATED', 960, 215, A("he isn't related"), 6, 90, '(as far as we know)')],
            notes=[('remember her', 1290, 900, A('Hold on to the name'), -4, 60, RED)])),
    ], pad_out=0.5))
    B.append(SilBlock(2.4, [(0, Board([('D', 'spongebob', 'SQUAREPANTS', 0.35), ('D', 'squidward', 'SQUIDWARD', 0.75)]))]))

    # ------------------------------------------------------------ C tier
    B.append(CH('C TIER', 'THE PUFFS'))
    B.append(VOBlock('vo2', 'C -tier is short', 'the show did this', shots=[
        (0, Tree(header='THE PUFF FAMILY', boxes=[
            bx('mrspuff', 'MRS. PUFF', 'pufferfish', C_PUFF, 640, 540, 0.1),
            bx(None, 'MR. PUFF', '???', C_UNK, 1280, 540, A('there was a Mr'), unknown=True),
        ], lines=[((640 + 190, 540), (1280 - 190, 540), A('there was a Mr', 0.3), False)])),
        (A('When Mr'), Footage('krustylove', end_at=82.4, tag=TAG['krustylove'])),
    ]))
    B.append(CLIP('krustylove', 82.4, 89.3, cut=None))
    B.append(VOBlock('vo2', "That's a real pufferfish", 'only gets you C -tier', shots=[
        (0, Still43('krustylove', 86.5, marks=[(A('a real pufferfish'), 217, 183, 150, 150)],
                    arrows=[], label=None)),
        (A('Her husband became a lamp'), Tree(boxes=[
            bx('mrspuff', 'MRS. PUFF', 'pufferfish', C_PUFF, 640, 540, 0.0),
            bx('pufflamp', 'MR. PUFF', 'lamp', C_UNK, 1280, 540, 0.25),
        ], lines=[((640 + 190, 540), (1280 - 190, 540), 0.4, False)],
            stamps=[('WIDOWED?', 960, 880, A('only gets you'), -7, 100, None)])),
    ], pad_out=0.5))
    B[-1].shots[0][1].label = 'LIVE ACTION. IN A CARTOON.'
    B[-1].shots[0][1].label_at = A('in live action')
    B.append(SilBlock(2.4, [(0, Board([('D', 'spongebob', 'SQUAREPANTS', None), ('D', 'squidward', 'SQUIDWARD', None),
                                        ('C', 'mrspuff', 'THE PUFFS', 0.4)]))]))

    # ------------------------------------------------------------ B tier
    B.append(CH('B TIER', 'MOTHER OF PEARL'))
    B.append(VOBlock('vo3', 'Mr. Krabs gets beat here', 'yells this', shots=[
        (0, Tree(boxes=[bx('krabs', 'MR. KRABS', 'crab', C_KR, 960, 540, 0.1)],
                 notes=[('October 2, 1999', 960, 900, A('On October 2nd'), -2, 64, RED)])),
        (A('walk up to the Krusty Krab'), Footage('musclebob', end_at=239.44, tag=TAG['musclebob'], z=(1.0, 1.04))),
    ]))
    B.append(CLIP('musclebob', 239.44, 240.35, cut=None, pad=0.15))
    B.append(VOBlock('vo3', "It's a real expression", 'has never been confused about Pearl', shots=[
        (0, Tree(header='THE KRABS FAMILY', boxes=[
            bx('krabs', 'MR. KRABS', 'crab', C_KR, 560, 335, 0.05),
            bx(None, 'MOM', '???', C_UNK, 1360, 335, A('biggest unanswered question'), unknown=True),
            bx('pearl', 'PEARL', 'whale', C_GR, 960, 800, A('His daughter Pearl')),
        ], lines=couple_lines(560, 1360, 335, 1.0, A('biggest unanswered question', 0.3), 800, at_child=A('His daughter Pearl', -0.1)),
            notes=[('crab', 330, 610, A("He's a Krab"), -5, 58, RED), ('whale?!', 1180, 990, A("He's a Krab", 0.3), 4, 58, RED)])),
        (A('and I searched every transcript'), Search("Pearl's mother", '0 RESULTS', A('I searched every', 0.3), A('is never named'),
                                                       stamp=('NEVER NAMED', A('nobody ever explains')))),
        (A('The closest the show gets'), Footage('marriedmoney', 1090, z=(1.04, 1.12), tag=TAG['marriedmoney'])),
        (A('The only answer that exists'), Card(title='OFF-SCREEN SOURCE', cut='flash', items=[
            ('type', 'Official SpongeBob trivia book (2000)', 70, 168, 48, A('In an official trivia book'), A('from 2000', end=True), 'type', K.INK),
            ('type', 'Mr. Krabs, about Pearl:', 70, 292, 48, A('Krabs says this about Pearl'), A('about Pearl', end=True), 'type', K.INK),
            ('type', '"She\'s a whale, y\'see.', 70, 400, 62, A("She's a whale, you see"), A('you see', end=True), 'type', (150, 40, 45)),
            ('type', ' Takes after her mother that way."', 70, 480, 62, A('Takes after her mother'), A('that way', end=True), 'type', (150, 40, 45)),
        ], stamps=[('NOT IN AN EPISODE', 1380, 860, A('off -screen', 0.1), -9, 84, None)])),
        (A('So according to a book'), Tree(header='KRABS FAMILY (PER A BOOK)', boxes=[
            bx('krabs', 'MR. KRABS', 'crab', C_KR, 560, 335, -1),
            bx(None, 'MOM', 'whale (book)', C_UNK, 1360, 335, -1, unknown=True),
            bx('pearl', 'PEARL', 'whale', C_GR, 960, 800, -1),
        ], lines=couple_lines(560, 1360, 335, 1.0, -1, 800, at_child=-1), cut='whoosh')),
        (A('And reportedly'), Card(title='REPORTEDLY', cut='flash', items=[
            ('type', 'Vincent Waller (later ran the show):', 70, 168, 48, A('Vincent Waller'), A('later ran the show', end=True), 'type', K.INK),
            ('type', 'a Pearl origin story was planned...', 70, 292, 48, A('once said'), A('was planned', end=True), 'type', K.INK),
            ('type', '...and Stephen Hillenburg shelved it.', 70, 416, 48, A('and Steven Hillenburg'), A('shelved it', end=True), 'type', K.INK),
        ], redact=[(64, 286, 1080, 62, A("we didn't need to know"))],
            stamps=[('UNCONFIRMED', 1400, 180, A('And reportedly', 0.2), 8, 84, None),
                    ('SHELVED', 1300, 860, A('shelved it', -0.1), -10, 110, None)])),
        (A('Plankton, at least'), Footage('algae', end_at=139.5, tag=TAG['algae'])),
    ]))
    B.append(CLIP('algae', 139.5, 144.8, cut=None))
    B.append(VOBlock('vo3', 'She is a whale, Plankton', 'hits him with this', shots=[
        (0, Footage('onecoarse', 240.5, z=(1.08, 1.16))),
        (A('So what does Mr'), Polaroid('marriedmoney', 725.3, 'Married to Money, 2016')),
    ]))
    B.append(CLIP('marriedmoney', 725.3, 732.9, cut=None))
    B.append(VOBlock('vo3', 'And then, he does', 'meet his daughter', shots=[
        (0, Footage('marriedmoney', 798.0, z=(1.0, 1.08))),
        (A('Plankton is secretly'), Footage('marriedmoney', 814.0, z=(1.02, 1.08))),
        (A('brings her home'), Footage('marriedmoney', end_at=909.4)),
    ]))
    B.append(CLIP('marriedmoney', 909.4, 913.9, cut=None))
    B.append(VOBlock('vo3', 'The wedding actually happens', 'calls her this', shots=[
        (0, Footage('marriedmoney', end_at=1121.1)),
    ]))
    B.append(CLIP('marriedmoney', 1121.1, 1124.6, cut=None))
    B.append(VOBlock('vo3', 'In the entire series', "It didn't last", shots=[
        (0, Search('Mrs. Krabs', '1 RESULT', A('the only person', -0.6), A('anyone calls'), res_color=(63, 140, 74))),
        (A('is a pile of money'), Tree(boxes=[
            bx('krabs', 'MR. KRABS', 'crab', C_KR, 640, 540, 0.0),
            bx('cashina', 'MRS. KRABS', 'cash', C_PL, 1280, 540, 0.2),
        ], lines=[((640 + 190, 540), (1280 - 190, 540), 0.35, False)],
            notes=[('(Plankton inside)', 1280, 870, A('with Plankton inside'), -3, 54, RED)],
            stamps=[("IT DIDN'T LAST", 960, 160, A("It didn't last"), 4, 90, None)])),
    ]))
    B.append(CLIP('marriedmoney', 1299.8, 1303.9))
    B.append(VOBlock('vo3', 'Plankton came close', "proposes to Mr. Krabs' mom", shots=[
        (0, Polaroid('enemyinlaw', None, 'Enemy In-Law, 2005')),
        (A('he proposes to'), Footage('enemyinlaw', 549.0, z=(1.0, 1.08))),
    ]))
    B.append(CLIP('enemyinlaw', 568.0, 573.5))
    B.append(VOBlock('vo3', 'She turned him down', 'he explains why', shots=[
        (0, Footage('enemyinlaw', 579.0)),
        (A('But Plankton was one yes away'), Tree(boxes=[
            bx('mamakrabs', 'MAMA KRABS', 'crab', C_KR, 700, 250, 0.05, s=0.85),
            bx('plankton', 'PLANKTON', 'copepod', C_PL, 1220, 250, 0.25, s=0.85),
            bx('krabs', 'MR. KRABS', 'crab', C_KR, 700, 790, 0.45, s=0.85),
            bx('pearl', 'PEARL', 'whale', C_GR, 1220, 790, 0.65, s=0.85),
        ], lines=[((700 + hw(.85), 250), (1220 - hw(.85), 250), 0.35, True),
                  ((700, 250 + hh(.85)), (700, 790 - hh(.85)), 0.55, False),
                  ((700 + hw(.85), 790), (1220 - hw(.85), 790), 0.75, False)],
            notes=[('step-grandpa?!', 1560, 520, A('step -grandpa'), -6, 60, RED),
                   ('fears whales', 1560, 1010, A('Plankton fears most'), -3, 54, RED)],
            stamps=[('DECLINED', 960, 520, 0.9, 5, 70, None)])),
        (A('In One Course Meal'), Polaroid('onecoarse', 261.4, 'One Coarse Meal, 2010')),
    ]))
    B.append(CLIP('onecoarse', 261.4, 264.5, cut=None))
    B.append(VOBlock('vo3', 'That night, he has a nightmare', 'bearded Planktons', shots=[
        (0, Footage('onecoarse', 367.0, z=(1.0, 1.06))),
        (A('And waiting in her stomach'), Footage('onecoarse', end_at=394.1)),
    ]))
    B.append(CLIP('onecoarse', 394.1, 397.9, cut=None))
    B.append(VOBlock('vo3', "So, in Plankton's head", 'is a blank page', shots=[
        (0, Footage('onecoarse', 397.9, z=(1.0, 1.1), cut=None)),
        (A('The Krabs family only stays'), Tree(header='THE KRABS FAMILY', boxes=[
            bx('krabs', 'MR. KRABS', 'crab', C_KR, 560, 335, -1),
            bx(None, 'MOM', '???', C_UNK, 1360, 335, -1, unknown=True),
            bx('pearl', 'PEARL', 'whale', C_GR, 960, 800, -1),
        ], lines=couple_lines(560, 1360, 335, 1.0, -1, 800, at_child=-1),
            stamps=[('BLANK PAGE', 1360, 720, A('blank page', -0.1), -9, 100, None)])),
    ], pad_out=0.5))
    BE = [('D', 'spongebob', 'SQUAREPANTS', None), ('D', 'squidward', 'SQUIDWARD', None), ('C', 'mrspuff', 'THE PUFFS', None)]
    B.append(SilBlock(2.4, [(0, Board(BE + [('B', 'krabs', 'KRABS', 0.4)]))]))
    BE.append(('B', 'krabs', 'KRABS', None))

    # ------------------------------------------------------------ A tier
    B.append(CH('A TIER', 'EVERY PLANKTON', 'marries a machine'))
    B.append(VOBlock('vo4', 'Plankton gets eight here', 'Her name is Karen', shots=[
        (0, Tree(header='THE PLANKTON FAMILY', boxes=[
            bx('plankton', 'PLANKTON', 'copepod', C_PL, 640, 540, 0.05),
            bx('karen', 'KAREN', 'computer', C_KA, 1280, 540, A('married a computer')),
        ], lines=[((640 + 190, 540), (1280 - 190, 540), A('married a computer', 0.3), False)],
            stamps=[('VERY COMMITTED', 960, 900, A('how committed'), -6, 90, None)])),
        (A('In Dunces and Dragons'), Polaroid('dunces', None, 'Dunces and Dragons, 2006')),
        (A('has a crystal ball'), Footage('dunces', 771.72, speed=0.01, z=(1.0, 1.15))),
    ]))
    B.append(CLIP('dunces', 771.8, 775.1, cut=None))
    B.append(VOBlock('vo4', 'Different century, same Karen', 'family is unusual', shots=[
        (0, Tree(boxes=[
            bx('karenball', 'KAREN', 'crystal ball', C_KA, 640, 540, 0.05),
            bx('karen', 'KAREN', 'computer', C_KA, 1280, 540, 0.3),
        ], notes=[('=', 960, 520, 0.55, 0, 160, RED)])),
        (A('Even Plankton has noticed'), Footage('algae', end_at=167.3, tag=TAG['algae'])),
    ]))
    B.append(CLIP('algae', 167.3, 170.9, cut=None))
    B.append(VOBlock('vo4', 'In Single Cell Anniversary', 'it goes after him', shots=[
        (0, Polaroid('singlecell', None, 'Single Cell Anniversary, 2009')),
        (A('and her screen switches'), Footage('singlecell', end_at=644.1)),
    ]))
    B.append(CLIP('singlecell', 644.1, 652.9, cut=None))
    B.append(VOBlock('vo4', 'Remember that line', 'It comes true', shots=[
        (0, Card(title='EXHIBIT B', cut='flash', items=[
            ('fade', '"She could have been', 70, 230, 76, 0.0, None, 'type', K.INK),
            ('fade', ' with an ATM."', 70, 330, 76, 0.15, None, 'type', K.INK),
            ('fade', 'Emergency Mother In-Law Program, 2009', 70, 470, 44, 0.3, None, 'type', (150, 40, 45)),
        ], stamps=[('REMEMBER THIS', 1350, 850, A('It comes true'), -9, 96, None)])),
    ], pad_out=0.35))
    B.append(VOBlock('vo4p', 'Back to Chip', 'old computer chip', shots=[
        (0, Footage('karensbaby', end_at=749.7, tag=TAG['karensbaby'])),
    ]))
    B.append(CLIP('karensbaby', 749.7, 751.9, cut=None))
    B.append(VOBlock('vo4', 'Then Chip goes through', 'she has to ask this', shots=[
        (0, Footage('karensbaby', 845.5, z=(1.0, 1.05))),
        (A("Then he's a little gadget"), Footage('karensbaby', 888.0)),
        (A('gets shaken back out'), Footage('karensbaby', 913.5)),
        (A('and comes out a teenage'), Footage('karensbaby', 920.0)),
        (A('The first thing he does'), Footage('karensbaby', end_at=935.5)),
    ]))
    B.append(CLIP('karensbaby', 935.5, 938.75, cut=None))
    B.append(VOBlock('vo4', "Then he's a full computer", 'says this', shots=[
        (0, Footage('karensbaby', end_at=1251.0)),
    ]))
    B.append(CLIP('karensbaby', 1251.0, 1256.7, cut=None))
    B.append(VOBlock('vo4', "If you've seen my Plankton", 'heard that one before', shots=[
        (0, BigText([('"I WENT TO COLLEGE."', 'anton', 150, K.INK, 960, 470, 0.05),
                     ('heard it before?', 'marker', 70, RED, 1240, 650, A("you've heard that one"))])),
    ], pad_out=0.25))
    B.append(CLIP('karensbaby', 1267.2, 1268.9))
    B.append(VOBlock('vo4', 'Chip graduates', 'with is Mr. Krabs', shots=[
        (0, Footage('karensbaby', end_at=1301.6)),
    ]))
    B.append(CLIP('karensbaby', 1301.6, 1303.0, cut=None))
    B.append(CLIP('karensbaby', 1306.9, 1310.3))
    B.append(VOBlock('vo4', 'The mother -in -law program said', 'in the family anyway', shots=[
        (0, Tree(header='THE PLANKTON FAMILY', boxes=[
            bx('plankton', 'PLANKTON', 'copepod', C_PL, 560, 335, -1),
            bx('karen', 'KAREN', 'computer', C_KA, 1360, 335, -1),
            bx('chipatm', 'CHIP', 'ATM', C_CHIP, 960, 800, A('Ten years later')),
        ], lines=couple_lines(560, 1360, 335, 1.0, -1, 800, at_child=A('Ten years later', -0.2)),
            notes=[('"could have been with an ATM"', 420, 690, 0.1, -3, 44, RED)],
            stamps=[('IT CAME TRUE', 1500, 760, A('she got one in the family'), -9, 96, None)])),
    ]))
    B.append(VOBlock('vo4', 'And earlier in that episode', 'membership fee', shots=[
        (0, Footage('karensbaby', end_at=1103.6)),
    ]))
    B.append(CLIP('karensbaby', 1103.6, 1107.4, cut=None))
    B.append(VOBlock('vo4', 'Plankton goes in after him', 'Plankton goes in after him', shots=[
        (0, Footage('karensbaby', end_at=1158.2)),
    ], pad_out=0.1))
    B.append(CLIP('karensbaby', 1158.2, 1160.5, cut=None))
    B.append(CLIP('karensbaby', 1178.1, 1179.05))
    B.append(CLIP('karensbaby', 1186.1, 1187.9))
    B.append(VOBlock('vo4', "So, I'll say it", 'Fight me in the comments', shots=[
        (0, BigText([('PLANKTON  >  MR. KRABS', 'anton', 150, K.INK, 960, 470, A('Plankton is a better dad')),
                     ('(as a dad)', 'marker', 70, RED, 1300, 640, A('better dad'))])),
        (A("Yes, he's also the reason"), Footage('karensbaby', 1025.0, z=(1.0, 1.06))),
        (A('I said better'), BigText([('BETTER.', 'anton', 190, K.INK, 960, 400, 0.0),
                                      ('NOT GOOD.', 'anton', 190, (196, 38, 45), 960, 640, A('not good'))])),
        (A('One of them walked into'), Footage('karensbaby', 1163.0, z=(1.0, 1.06))),
        (A('The other one looked'), Footage('marriedmoney', 1095.0, z=(1.0, 1.06))),
        (A('Fight me in the comments'), BigText([('FIGHT ME', 'anton', 260, (196, 38, 45), 960, 470, 0.0),
                                                 ('in the comments', 'marker', 80, K.INK, 960, 700, 0.35)])),
    ], pad_out=0.6, sfx=[(A('Fight me'), S.hit(-14))]))
    B.append(SilBlock(2.4, [(0, Board(BE + [('A', 'plankton', 'PLANKTON', 0.4)]))]))
    BE.append(('A', 'plankton', 'PLANKTON', None))
    B.append(VOBlock('vo4', 'Quick thing before we get to the inbreeding', 'help the channel', label='Quick favor', shots=[
        (0, Card(title='NOTICE TO VIEWERS', cut='flash', items=[
            ('type', 'Subscribing ........ FREE', 70, 230, 64, A('subscribing is free'), A('is free', end=True), 'type', K.INK),
            ('type', 'On back order ...... NO', 70, 354, 64, A('unlike Karen'), A('backorder', end=True), 'type', K.INK),
            ('type', 'Helps the channel .. YES', 70, 478, 64, A('It really does help'), A('the channel', end=True), 'type', K.INK),
        ], stamps=[('SUBSCRIBED', 1380, 860, A('the channel', 0.15), -10, 120, None)])),
    ], pad_out=0.7))

    # ------------------------------------------------------------ S tier
    B.append(CH('S TIER', 'THE STARS'))
    B.append(VOBlock('vo5', 'S -tier goes to the Star Family', 'shows up with proof', shots=[
        (0, Polaroid('ruleofdumb', None, 'Rule of Dumb, 2007')),
        (A('a minister shows up'), Footage('ruleofdumb', end_at=108.7)),
    ]))
    B.append(CLIP('ruleofdumb', 108.7, 120.8, cut=None))
    M = 1.0
    B.append(VOBlock('vo5', 'The show actually drew', 'cleans it off', label='The royal family tree', shots=[
        (0, Still43('ruleofdumb', 109.5, marks=[
            (A('King Amoeba'), 265, 150, 60, 55), (A('Queen Mildew'), 410, 150, 60, 55), (A('Yorick'), 115, 330, 55, 60),
            (A('princes and princesses'), 255, 350, 50, 55), (A('princes and princesses', 0.2), 350, 370, 50, 55),
            (A('princes and princesses', 0.4), 500, 340, 50, 55)])),
        (A('Then Ma Tuckett'), Still43('ruleofdumb', 113.6, marks=[
            (A('Ma Tuckett'), 125, 370, 60, 60), (A('Billy Bob'), 260, 360, 60, 60)], cut='shutter')),
        (A('Hanging off them'), Still43('ruleofdumb', 114.3, marks=[
            (A('named Sluggo'), 90, 360, 60, 60), (A('Then Herb'), 270, 310, 55, 60), (A('and Margie'), 400, 310, 55, 60)], cut='shutter')),
        (A('and then Patrick'), Still43('ruleofdumb', 116.6, marks=[(A('and then Patrick', 0.3), 290, 210, 90, 110)], cut='shutter')),
        (A("There's also a coffee stain"), Still43('ruleofdumb', 632.0, marks=[(A('coffee stain'), 230, 220, 80, 70)], cut='shutter')),
        (A('at the end of the episode'), Footage('ruleofdumb', end_at=630.5)),
    ]))
    B.append(CLIP('ruleofdumb', 630.5, 638.3, cut=None))
    B.append(CLIP('ruleofdumb', 642.7, 644.3))
    B.append(VOBlock('vo5', 'Under the stain is Gary', 'bowl on the floor', shots=[
        (0, Still43('ruleofdumb', 634.6, marks=[(A('is Gary'), 230, 220, 70, 65), (A('Sluggo the slug'), 250, 75, 70, 60)],
                    arrows=[(A('hanging right off'), (230, 160), (250, 125))])),
        (A('Now, follow the lines'), Tree(boxes=[
            bx('billybob', 'BILLY BOB', 'starfish', C_STAR, 960, 190, 0.05, s=0.66),
            bx('sluggo', 'SLUGGO', 'slug', C_ROY, 560, 540, A('Sluggo and Herb'), s=0.66),
            bx('herb', 'HERB', 'starfish', C_STAR, 1360, 540, A('and Herb'), s=0.66),
            bx('gary', 'GARY', 'snail', C_ROY, 560, 890, A('Grandpa to Patrick', 0.6), s=0.66),
            bx('patrick', 'PATRICK', 'starfish', C_STAR, 1360, 890, A('Grandpa to Patrick'), s=0.66),
        ], lines=[((960, 190 + hh(.66)), (960, 365), A('come down from'), False),
                  ((560, 365), (1360, 365), A('come down from', 0.2), False),
                  ((560, 365), (560, 540 - hh(.66)), A('come down from', 0.4), False),
                  ((1360, 365), (1360, 540 - hh(.66)), A('come down from', 0.4), False),
                  ((560, 540 + hh(.66)), (560, 890 - hh(.66)), A('Grandpa to Patrick', 0.6), False),
                  ((1360, 540 + hh(.66)), (1360, 890 - hh(.66)), A('Grandpa to Patrick'), False),
                  ((560 + hw(.66), 890), (1360 - hw(.66), 890), A('are cousins'), True)],
            notes=[('grandpa', 1290, 170, A('Billy Bob is Grandpa'), -4, 60, RED)],
            stamps=[('COUSINS', 960, 760, A('are cousins', 0.2), -7, 100, None)], z=(1.0, 1.02))),
        (A('Which means'), Footage('ruleofdumb', 644.3, speed=0.5, z=(1.0, 1.1))),
    ]))
    B.append(VOBlock('vo5', "And that's the original show", 'coming to visit', shots=[
        (0, Polaroid('witch_cc', None, 'The Patrick Star Show, 2023')),
        (A('One day, her grandma'), Footage('witch_cc', end_at=253.0, tag=TAG['witch_cc'], z=(1.34, 1.4), cy=364)),
    ]))
    B.append(CLIP('witch_cc', 253.0, 257.5, cut=None))
    s = 0.66
    B.append(VOBlock('vo5', 'Agnes Steelhead is a witch', 'which grandkid she likes', shots=[
        (0, Footage('witch_cc', 284.0, **CC)),
        (A('Her daughter is Bunny'), Tree(boxes=[
            bx('agnes', 'AGNES', 'squid witch', C_PUR, 960, 190, 0.0, s=s),
            bx('bunny', 'BUNNY', 'starfish', C_STAR, 760, 540, 0.15, s=s),
            bx('cecil', 'CECIL', 'starfish', C_STAR, 1160, 540, A("Patrick's mom"), s=s),
            bx('squidina', 'SQUIDINA', 'squid', C_PUR, 760, 890, A('that starfish had a squid'), s=s),
            bx('patrick', 'PATRICK', 'starfish', C_STAR, 1160, 890, A('that starfish had a squid', 0.25), s=s),
        ], lines=[((960, 190 + hh(s)), (960, 365), 0.1, False), ((760, 365), (960, 365), 0.15, False),
                  ((760, 365), (760, 540 - hh(s)), 0.2, False),
                  ((760 + hw(s), 540), (1160 - hw(s), 540), A("Patrick's mom", 0.2), False),
                  ((960, 540), (960, 715), A('that starfish had a squid', -0.1), False),
                  ((760, 715), (1160, 715), A('that starfish had a squid'), False),
                  ((760, 715), (760, 890 - hh(s)), A('that starfish had a squid', 0.1), False),
                  ((1160, 715), (1160, 890 - hh(s)), A('that starfish had a squid', 0.2), False)],
            notes=[('squid', 1290, 170, A('So a squid -shaped'), -4, 64, RED),
                   ('starfish', 450, 520, A('had a starfish'), -4, 64, RED),
                   ('squid', 450, 880, A('that starfish had a squid', 0.1), -4, 64, RED)])),
        (A('Grandma also knows'), Footage('witch_cc', end_at=298.44, **CC)),
    ]))
    B.append(CLIP('witch_cc', 298.44, 300.92, cut=None))
    B.append(VOBlock('vo5', "She's not big on her son -in -law", 'either', shots=[
        (0, Footage('witch_cc', end_at=310.24, **CC)),
    ]))
    B.append(CLIP('witch_cc', 310.24, 316.4, cut=None))
    B.append(SilBlock(2.4, [(0, Board(BE + [('S', 'patrick', 'THE STARS', 0.4)]))]))
    BE.append(('S', 'patrick', 'THE STARS', None))

    # ------------------------------------------------------------ off the chart
    B.append(CH('OFF THE CHART', 'THE RULE'))
    B.append(VOBlock('vo6', "So here's the rule I promised", 'better than the show ever has', shots=[
        (0, Lineup(title='EVERY KID IN THIS VIDEO', items=[
            ('pearl', 'PEARL', 'whale', A('Pearl is a whale')),
            ('chipatm', 'CHIP', 'computer', A('Chip is a computer')),
            ('gary', 'GARY', 'snail', A('Gary is a whole snail')),
            ('squidina', 'SQUIDINA', 'squid', A('Squidina takes after')),
            ('bunny', 'BUNNY', 'starfish', A('and Bunny came out')),
        ], stamps=[('NO BLENDING', 960, 900, A('Nobody in Bikini Bottom blends'), -6, 120, None)])),
        (A('You come out as one whole'), Card(title='CASE NOTES', rot=-1.2, cut='flash', items=[
            ('fade', 'BIKINI BOTTOM BABIES, RULE #1:', 70, 240, 76, -5.0, None, 'type', K.INK),
            ('fade', 'NOBODY BLENDS.', 70, 376, 96, -5.0, None, 'type', (150, 40, 45)),
        ], redact=[(70, 380, 1180, 90, -5.0)], unredact=0.15,
            stamps=[('EXPLAINS PEARL', 1340, 860, A('it explains Pearl'), -9, 100, None)])),
    ], pad_out=0.4))
    B.append(VOBlock('vo6', 'And in the Krusty Bucket', 'Plankton breaks it', shots=[
        (0, Polaroid('krustybucket', 81.1, 'The Krusty Bucket, 2019')),
    ]))
    B.append(CLIP('krustybucket', 81.1, 93.95, cut=None))
    B.append(VOBlock('vo6', 'Plan Krab', 'Plankton loves him', shots=[
        (0, Tree(header='THE ONLY MIXED KID', boxes=[
            bx('krabs', 'MR. KRABS', 'crab', C_KR, 560, 335, 0.0),
            bx('plankton', 'PLANKTON', 'copepod', C_PL, 1360, 335, 0.0),
            bx('plankrab', 'PLANKRAB', 'half and half', C_ROY, 960, 800, 0.35),
        ], lines=couple_lines(560, 1360, 335, 1.0, 0.1, 800, at_child=0.25),
            notes=[('half crab', 560, 680, A('Half Krab'), -4, 60, RED), ('half plankton', 1380, 680, A('half Plankton'), 4, 60, RED)])),
        (A('And for a while'), Footage('krustybucket', end_at=162.8)),
    ]))
    B.append(CLIP('krustybucket', 162.8, 166.3, cut=None))
    B.append(VOBlock('vo6', 'Then Plan Krab rips', 'shake hands', shots=[
        (0, Footage('krustybucket', 591.0, speed=1.5)),
        (A("Krab's referees"), Footage('krustybucket', 615.5)),
        (A('they have to shake hands'), Footage('krustybucket', end_at=634.0)),
    ]))
    B.append(CLIP('krustybucket', 634.0, 638.3, cut=None))
    B.append(VOBlock('vo6', 'And they melt', 'still holding on', shots=[
        (0, Footage('krustybucket', 638.6, speed=0.45, z=(1.0, 1.12), sfx=[(A('And they melt'), S.melt(-15, 1.6))])),
    ]))
    B.append(CLIP('krustybucket', 643.8, 645.8))
    B.append(VOBlock('vo6', "He's the only kid", 'goes off the chart', shots=[
        (0, Tree(boxes=[bx('plankrab', 'PLANKRAB', 'half and half', C_ROY, 960, 520, 0.05)],
                 stamps=[('MELTED', 1320, 740, A("didn't make it"), -12, 130, None)])),
        (A("That's why Plan Krab"), Board(BE, offchart=('plankrab', 'PLANKRAB', A('off the chart', -0.2)))),
    ], pad_out=0.9))

    # ------------------------------------------------------------ finale
    B.append(CH('FINALE', 'ONE TREE'))
    B.append(VOBlock('vo6', 'One more family', 'over for a surprise', shots=[
        (0, Polaroid('sheldon_cc', None, 'SpongeBob, "Sheldon SquarePants", 2024')),
        (A("SpongeBob's parents call him"), Footage('sheldon_cc', 95.0, **CC)),
    ]))
    B.append(CLIP('sheldon_cc', 115.98, 117.62))
    B.append(VOBlock('vo6', 'Sheldon is Plankton', 'And it worked', shots=[
        (0, Tree(boxes=[bx('sheldon', 'SHELDON', 'copepod', C_PL, 960, 520, 0.05)],
                 notes=[('= Plankton', 1330, 330, A('is Plankton'), -5, 70, RED),
                        ("(his first name)", 1330, 760, A("That's his first name"), 4, 56, RED)])),
        (A('He left himself in a basket'), Footage('sheldon_cc', end_at=137.6, **CC)),
    ]))
    B.append(CLIP('sheldon_cc', 137.6, 144.0, cut=None))
    B.append(CLIP('sheldon_cc', 147.48, 149.64))
    B.append(VOBlock('vo6', 'So for one episode', 'his new parents do this', shots=[
        (0, Tree(header='THE SQUAREPANTS FAMILY (2024)', boxes=[
            bx('margaret', 'MARGARET', 'sponge', C_SQ, 560, 300, 0.0, s=0.9),
            bx('harold', 'HAROLD', 'sponge', C_SQ, 1360, 300, 0.0, s=0.9),
            bx('spongebob', 'SPONGEBOB', 'sponge', C_SQ, 760, 760, 0.1, s=0.9),
            bx('sheldon', 'SHELDON', 'copepod', C_PL, 1160, 760, 0.3, s=0.9),
        ], lines=[((560 + hw(.9), 300), (1360 - hw(.9), 300), 0.0, False), ((960, 300), (960, 530), 0.05, False),
                  ((760, 530), (1160, 530), 0.1, False), ((760, 530), (760, 760 - hh(.9)), 0.15, False),
                  ((1160, 530), (1160, 760 - hh(.9)), 0.3, False)],
            notes=[('told you', 1560, 860, A('the 2024 I warned you'), -6, 64, RED)])),
        (A("It doesn't last"), Footage('sheldon_cc', 613.0, **CC)),
        (A('and his new parents do this'), Footage('sheldon_cc', end_at=635.3, **CC)),
    ]))
    B.append(CLIP('sheldon_cc', 635.3, 641.4, cut=None))
    B.append(VOBlock('vo6', "And they leave him on the Star's doorstep", "Star's doorstep", shots=[
        (0, Footage('sheldon_cc', end_at=651.9, **CC)),
    ], pad_out=0.1))
    B.append(CLIP('sheldon_cc', 651.9, 655.2, cut=None))
    B.append(CLIP('sheldon_cc', 657.18, 659.5))
    s = 0.55
    Y1, Y2, Y3 = 170, 540, 900
    big = [
        bx('plankton', 'PLANKTON', 'copepod', C_PL, 960, Y2, 0.05, s=0.62),
        bx('harold', 'HAROLD', 'sponge', C_SQ, 250, Y1, A('Squarepants family'), s=s),
        bx('margaret', 'MARGARET', 'sponge', C_SQ, 480, Y1, A('Squarepants family', 0.12), s=s),
        bx('bunny', 'BUNNY', 'starfish', C_STAR, 1440, Y1, A('and the Star family'), s=s),
        bx('cecil', 'CECIL', 'starfish', C_STAR, 1670, Y1, A('and the Star family', 0.12), s=s),
        bx('mamakrabs', 'MAMA KRABS', 'crab', C_KR, 250, Y3, A('came one yes away'), s=s),
        bx('krabs', 'MR. KRABS', 'crab', C_KR, 480, Y3, A('made a kid with Mr'), s=s),
        bx('plankrab', 'PLANKRAB', 'melted', C_ROY, 820, Y3, A('in a lab'), s=s),
        bx('karen', 'KAREN', 'computer', C_KA, 1440, Y2, A('Karen is Cecil'), s=s),
        bx('chipatm', 'CHIP', 'ATM', C_CHIP, 1440, Y3, A('Chip the ATM'), s=s),
        bx('gary', 'GARY', 'king (snail)', C_ROY, 1700, Y3, A('held by a snail'), s=s),
    ]
    lines = [((365, Y1 + hh(s)), (960 - hw(.62), Y2 - 60), A('Squarepants family', 0.25), False),
             ((1555, Y1 + hh(s)), (960 + hw(.62), Y2 - 60), A('and the Star family', 0.25), False),
             ((250 + hw(s), Y3 - 40), (960 - hw(.62), Y2 + 60), A('came one yes away', 0.2), True),
             ((480 + hw(s), Y3), (820 - hw(s), Y3), A('in a lab', 0.15), False),
             ((960, Y2 + hh(.62)), (820 + hw(s) * 0.4, Y3 - hh(s)), A('in a lab', 0.25), False),
             ((960 + hw(.62), Y2), (1440 - hw(s), Y2), A('Karen is Cecil', 0.2), False),
             ((1440, Y2 + hh(s)), (1440, Y3 - hh(s)), A('Chip the ATM', 0.2), False),
             ((1440 + hw(s), Y3), (1700 - hw(s), Y3), A('held by a snail', 0.2), True)]
    B.append(VOBlock('vo6', 'Plankton has now been adopted', 'one thing to say about it', label='One tree', shots=[
        (0, Tree(boxes=big, lines=lines, z=(1.0, 1.06), cut='flash',
                 notes=[('next in line?', 1700, 730, A('in line for a throne'), -3, 44, RED)],
                 stamps=[('THE FAMILY TREE', 960, 290, A('basically is the family tree'), -8, 96, None)])),
    ], pad_out=0.35))
    B.append(CLIP('sheldon_cc', 673.3, 675.6, pad=0.9, fade_out=0.6))
    B.append(SilBlock(12.0, [(0, EndCard())], label='End'))
    return B
