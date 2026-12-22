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

def dataset(encodé, K):     # K la taille du contexte
    e = []
    c = []
    for i in range(len(encodé)-K) : # Précision apporté par Opus 5.5, effectivement ça ne marche que si K est plus petit que le contexte
        e.append(encodé[i:i+K])
        c.append(encodé[i+K])
    e = torch.tensor(e)
    c = torch.tensor(c)
    return e, c


texte = "ababac"
K = 3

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
e, c = dataset(encodé, K)
print(e,c)
