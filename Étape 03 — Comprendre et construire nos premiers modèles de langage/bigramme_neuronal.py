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


texte = "ababac"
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
print(e) # Affiche le tensor e
print(c) # Affiche le tensor c
print(c.shape)

print(W) # Affiche la matrice de logits W

logits = W[e]   # La liste de logits en fonction de la lettre du texte
print(logits)   # On remarque grad_fn=<IndexBackward0> qui est globalement une indication de ce qui sera utilisé, un peu comme mon out._backward = _backward
print(logits.shape) 

probabilites = torch.softmax(logits, dim=-1)  # Softmax divise l'exponentiel du logit, par la somme des exponentiel des logits de la liste
                                              # dim = 0 c'est les colonnes, 1 c'est les lignes et -1 c'est le dernier axe (utile quand y'a plusieurs dimensions ici dim=1 aurait suffit) 
print(probabilites)     # Pareil pour grad_fn=<SoftmaxBackward0>, indication pour le calcul de gradient
print(probabilites.shape)
