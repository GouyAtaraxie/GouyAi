import torch

torch.manual_seed(42)

def encoder(stoi, texte) :
    L=[]
    for i in range(len(texte)) :
        L.append(stoi[texte[i]])
    return L

def decoder(itos, encodé) :
    L=''
    for i in range(len(encodé)) :
        L += itos[encodé[i]]
    return L

@torch.no_grad()        # Inférence : pas de backward, donc on n'enregistre pas le graphe des gradients (économie mémoire/temps)
def generator(debut, long) :
    for _ in range(long) :
        id_tok = stoi[debut[-1:]]
        p = torch.softmax(W[id_tok], dim=-1)
        debut += itos[torch.multinomial(p, num_samples=1).item()]  # torch.multinomial(p, num_samples=1) c'est en gros le random.choices mais pour pytorch 
                                                                   # Et .item() c'est pour récupéré la valeur comme mon .data de autograd
    return debut


texte = """le petit chat dort sur le tapis rouge pendant que la pluie tombe sur la maison. le matin, le chat se leve et mange son pain. la souris regarde le chat depuis la porte de la cuisine. elle a faim mais le chat est trop grand. alors la souris attend que le chat parte dans le jardin. dans le jardin, le chat chasse les oiseaux et dort sous un arbre. pendant ce temps, la souris entre dans la cuisine et mange le pain du chat. le soir, le chat rentre a la maison et ne trouve plus son pain. le chat regarde la souris et la souris regarde le chat."""
L = []
stoi = {}
itos = {}
for character in texte :
    if character not in L :
        L.append(character)

for index, character in enumerate(L) :
    stoi[character] = index
    itos[index] = character
encodé = encoder(stoi, texte)

# Entrées
e = torch.tensor(encodé[:-1]) # tensor à partir de la liste encodé. (Un peu comme Value de l'étape 02)

# Cible 
c = torch.tensor(encodé[1:])
#On crée la matrice de logits 
taille = len(stoi)
W = torch.randn(taille, taille, requires_grad=True) # Crée une matrice carré avec taille avec des nombres aléatoires, requires_grad=True dit qu'on pourra calculer des gradients
                                                    # D'après Opus 5.5, globalement c'est entre -1 et 1 68%, entre -2 et 2, 95% et entre -3 et 3 99.7%
"""print(e) # Affiche le tensor e
print(c) # Affiche le tensor c
print(c.shape)

print(W) # Affiche la matrice de logits W


print(logits)   # On remarque grad_fn=<IndexBackward0> qui est globalement une indication de ce qui sera utilisé, un peu comme mon out._backward = _backward
print(logits.shape) 


print(probabilites)     # Pareil pour grad_fn=<SoftmaxBackward0>, indication pour le calcul de gradient
print(probabilites.shape)"""

print(torch.softmax(W, dim=-1))

lr = 0.5
for step in range(10000):
    logits = W[e]   # La liste de logits en fonction de la lettre du texte
    probabilites = torch.softmax(logits, dim=-1)  # Softmax divise l'exponentiel du logit, par la somme des exponentiel des logits de la liste
                                              # dim = 0 c'est les colonnes, 1 c'est les lignes et -1 c'est le dernier axe (utile quand y'a plusieurs dimensions ici dim=1 aurait suffit) 

    ligne = torch.arange(len(c))    #tensor([0, 1, 2, 3, 4])
    colonne = c                     #tensor([1, 0, 1, 0, 2])

    log_proba = torch.log(probabilites[ligne, colonne])     # probabilites[ligne, colonne], renvois proba...[0][1], proba...[1][0] etc jusqu'à proba...[4][2]
                                                            # Ensuite on fait ln de toutes les valeurs du tenseur obtenu
    Loss = -log_proba.mean()
    if step%100 == 0 :
        print(f"Loss à l'étape {step} : {Loss :.4f}")

    Loss.backward()
    with torch.no_grad():
        W -= lr * W.grad

    W.grad = None

with torch.no_grad():
    probabilites = torch.softmax(W[e], dim=-1)
    Loss = -torch.log(probabilites[torch.arange(len(c)), c]).mean()  # torch.arange(len(c)) c'est pour faire un tenseur qui contient du liste de 0 à len(c) 
print(f"Loss finale : {Loss :.4f}")
print(torch.softmax(W, dim=-1))

"""
Résultat :

tensor([[0.3683, 0.2992, 0.3325],
        [0.5215, 0.1348, 0.3438],
        [0.8114, 0.0471, 0.1415]], grad_fn=<SoftmaxBackward0>)
Loss à l'étape 0 : 0.9633
Loss à l'étape 100 : 0.4090
Loss à l'étape 200 : 0.3954
Loss à l'étape 300 : 0.3909
Loss à l'étape 400 : 0.3886
Loss à l'étape 500 : 0.3873
Loss à l'étape 600 : 0.3864
Loss à l'étape 700 : 0.3857
Loss à l'étape 800 : 0.3853
Loss à l'étape 900 : 0.3849
Loss finale : 0.3846
tensor([[0.0022, 0.6656, 0.3322],
        [0.9967, 0.0015, 0.0018],
        [0.8114, 0.0471, 0.1415]], grad_fn=<SoftmaxBackward0>)

On remarque les 0.0022, 0.0015 et 0.0018 et non 0. C'est logique car on ne pourra jamais atteindre 0 à cause de softmax
"""

txt = generator('le', 200)
print(txt)