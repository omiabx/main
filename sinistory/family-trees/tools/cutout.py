import cv2, numpy as np, sys
def cut(path, rect, iters=8, fg_pts=(), bg_pts=()):
    img = cv2.imread(path)
    mask = np.zeros(img.shape[:2], np.uint8)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, rect, bgd, fgd, iters, cv2.GC_INIT_WITH_RECT)
    for (x, y, r) in fg_pts: cv2.circle(mask, (x, y), r, cv2.GC_FGD, -1)
    for (x, y, r) in bg_pts: cv2.circle(mask, (x, y), r, cv2.GC_BGD, -1)
    if fg_pts or bg_pts:
        cv2.grabCut(img, mask, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    # keep largest component, fill holes
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab == k, 255, 0).astype(np.uint8)
    inv = 255 - m
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0]: m[lab == i] = 255
    m = cv2.GaussianBlur(m, (3, 3), 0)
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA); rgba[..., 3] = m
    return rgba
if __name__ == '__main__':
    pass
