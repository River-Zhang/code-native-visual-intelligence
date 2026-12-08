random.seed(27)
np.random.seed(27)
source = input_rgb.astype(float)
height, width = H, W
yy, xx = np.mgrid[0:H, 0:W]
mask = np.zeros((H, W), dtype=bool)

def region(vertices):
    inside = np.zeros((H, W), dtype=bool)
    previous = vertices[-1]
    for current in vertices:
        left, top = previous
        right, bottom = current
        if bottom != top:
            inside ^= ((top > yy) != (bottom > yy)) & (xx < (right-left)*(yy-top)/(bottom-top)+left)
        previous = current
    return inside

mask |= region([(117,267),(123,254),(132,242),(143,236),(157,238),(166,246),(171,261),(167,283),(166,308),(166,326),(176,332),(193,317),(210,305),(236,295),(254,296),(266,300),(280,301),(288,310),(306,304),(306,315),(292,328),(278,339),(269,347),(220,352),(182,352),(157,349),(142,343),(141,326),(145,301),(148,274),(146,263),(138,262),(126,269)])
mask |= region([(143,341),(171,339),(190,348),(216,349),(246,344),(282,339),(298,343),(303,357),(289,371),(268,386),(242,394),(219,403),(184,416),(178,430),(162,440),(140,439),(132,431),(142,417),(148,405),(149,393),(143,382),(145,366),(141,353)])
mask |= region([(159,340),(171,321),(185,309),(204,300),(226,294),(253,292),(274,298),(286,305),(308,302),(309,318),(286,338),(259,350),(193,355)])
original_mask = mask.copy()
for expansion in range(3):
    mask |= np.roll(mask, 1, 0) | np.roll(mask, -1, 0) | np.roll(mask, 1, 1) | np.roll(mask, -1, 1)

result = source.copy()
mapped_y = yy.copy()
mapped_x = xx.copy()
known = ~mask
half_x, half_y = 18, 5
patch_y, patch_x = np.mgrid[-half_y:half_y+1, -half_x:half_x+1]
patch_y = patch_y.ravel()
patch_x = patch_x.ravel()
donor_ok = ~mask.copy()
for delta_y in range(-half_y, half_y+1):
    for delta_x in range(-half_x, half_x+1):
        donor_ok &= ~np.roll(np.roll(mask,delta_y,0),delta_x,1)
donor_ok[:half_y+1] = False
donor_ok[-half_y-1:] = False
donor_ok[:,:half_x+1] = False
donor_ok[:,-half_x-1:] = False
donors = {}
for row in range(230, 450):
    tolerance = 2 if row < 264 else 9
    valid = donor_ok.copy()
    valid[:max(0,row-tolerance)] = False
    valid[min(H,row+tolerance+1):] = False
    donors[row] = np.argwhere(valid)

remaining = mask.copy()
iterations = 0
while remaining.any():
    integral = np.pad(known.astype(float), ((1,0),(1,0))).cumsum(0).cumsum(1)
    candidates_y, candidates_x = np.where(remaining)
    top = candidates_y-half_y
    bottom = candidates_y+half_y+1
    left = candidates_x-half_x
    right = candidates_x+half_x+1
    counts = integral[bottom,right]-integral[top,right]-integral[bottom,left]+integral[top,left]
    choice = np.argmax(counts + np.random.random(len(counts))*0.1)
    target_y, target_x = candidates_y[choice], candidates_x[choice]
    rows = target_y + patch_y
    columns = target_x + patch_x
    support = known[rows,columns]
    options = donors[int(target_y)]
    if len(options)>650:
        options = options[np.random.choice(len(options),650,replace=False)]
    samples = source[options[:,0,None]+patch_y, options[:,1,None]+patch_x]
    target = result[rows,columns]
    differences = samples[:,support] - target[None,support]
    errors = np.mean(differences*differences,axis=(1,2))
    errors += (options[:,0]-target_y)**2*0.14
    best = np.argmin(errors)
    needed = remaining[rows,columns]
    result[rows[needed],columns[needed]] = samples[best,needed]
    mapped_y[rows[needed],columns[needed]] = options[best,0]+patch_y[needed]
    mapped_x[rows[needed],columns[needed]] = options[best,1]+patch_x[needed]
    known[rows[needed],columns[needed]] = True
    remaining[rows[needed],columns[needed]] = False
    iterations += 1

center = source[mapped_y,mapped_x]
horizontal = 0.5*(center[:,:-1]-source[mapped_y[:,:-1],np.minimum(W-1,mapped_x[:,:-1]+1)] + source[mapped_y[:,1:],np.maximum(0,mapped_x[:,1:]-1)]-center[:,1:])
vertical = 0.5*(center[:-1]-source[np.minimum(H-1,mapped_y[:-1]+1),mapped_x[:-1]] + source[np.maximum(0,mapped_y[1:]-1),mapped_x[1:]]-center[1:])
divergence = np.zeros_like(source)
divergence[:,:-1] += horizontal
divergence[:,1:] -= horizontal
divergence[:-1] += vertical
divergence[1:] -= vertical
min_y, max_y = 230, 448
min_x, max_x = 110, 318
active = mask[min_y:max_y,min_x:max_x]
fixed = source.copy()
fixed[mask] = 0
neighbors = np.roll(fixed,1,0)+np.roll(fixed,-1,0)+np.roll(fixed,1,1)+np.roll(fixed,-1,1)
rhs = (divergence+neighbors)[min_y:max_y,min_x:max_x]*active[:,:,None]
solution = result[min_y:max_y,min_x:max_x].copy()*active[:,:,None]
def laplacian(values):
    summed = 4*values-np.roll(values,1,0)-np.roll(values,-1,0)-np.roll(values,1,1)-np.roll(values,-1,1)
    return summed*active[:,:,None]
residual = rhs-laplacian(solution)
direction = residual.copy()
residual_norm = np.sum(residual*residual)
for iteration in range(280):
    applied = laplacian(direction)
    scale = residual_norm/max(1e-20,np.sum(direction*applied))
    solution += scale*direction
    residual -= scale*applied
    next_norm = np.sum(residual*residual)
    if next_norm < 0.01:
        break
    direction = residual+(next_norm/residual_norm)*direction
    residual_norm = next_norm
section = result[min_y:max_y,min_x:max_x]
section[active] = solution[active]

alpha = mask.astype(float)
for iteration in range(3):
    inner = mask.copy()
    for delta_y, delta_x in [(0,1),(0,-1),(1,0),(-1,0)]:
        inner &= np.roll(np.roll(mask,delta_y,0),delta_x,1)
    edge = mask & ~inner
    alpha[edge] = (iteration+1)/4
    mask = inner

paint = alpha>0
for row in range(H):
    for column in np.flatnonzero(paint[row]):
        color = tuple(np.clip(result[row,column],0,255))
        canvas.stroke([(int(column),row),(int(column)+0.01,row)],color,width=1,opacity=float(alpha[row,column]))
