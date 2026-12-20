import random

class Value :
    def __init__(self, value, _children=(), op=""):
        self.data = value
        #Pour les calculs de gradient voici la méthode :
        #Etape 1 : Dérivée local, on fait la dérivée partiel puis,
        #          on multiplie par le gradient amont qui représente
        #          le gradient du truc que tu viens de calculer
        #          (pour nous c'est out.grad). A REPRECISER
        #Etape 2 : Tu ajoutes à ça, les potentiels gradients que tu 
        #          avais déjà calculé avant et si y'en avait pas avant
        #          ça fait juste +0.        
        self.grad = 0.0
        #on initialise self._backward à une fonction qui ne fait rien
        self._backward = lambda: None 
        self.hist = _children
        self.op = op

    #Nom "__add__" pas au hasard mais bien obligation python pour faire c = a + b
    #Sinon j'aurais du faire c = Value.addition(a, b) ou alors c = a.addition(b)
    #donc moins pratique à écrire

    def __add__(self, other) :         
        #On crée un nouvel objet et non juste le résultat de l'opération 
        #pour garder toutes les propriétés
        out = Value(self.data + other.data, _children=(self, other), op = "+") 
        def _backward():
            #Dérivé local donne 1 donc on a bien toujours multiplication 
            #par gradient amont self.grad += 1 * out.grad
            self.grad += out.grad 
            other.grad += out.grad
        #On stocke la fonction qu'on vient de faire juste au
        #dessus et comme on met pas = _backward() elle n'est pas
        #encore exécuté, elle est juste attachée
        out._backward = _backward
        return out

    def __sub__(self, other) :
        return self + Value(-1.0) * other  

    def __mul__(self, other) :
        out = Value(self.data * other.data, _children=(self, other), op = "*")

        def _backward():
            #Dérivée local de xy donne y donc y * out.grad et y c'est other.data
            self.grad  += out.grad * other.data
            other.grad += out.grad * self.data
        out._backward = _backward
        return out
    
    def __pow__(self, exponent):
        out = Value(self.data ** exponent, _children=(self, ), op = f"**{exponent}")
    
        def _backward():
            #Dérivé local toujours classique qu'on multiplie par out.grad comme d'habitude
            self.grad  +=  exponent * (self.data ** (exponent-1)) * out.grad
        out._backward = _backward
        return out

    def relu(self) :
        out = Value(max(0, self.data), _children=(self,), op="ReLU")

        def _backward():
            if out.data == 0.0 :
                self.grad += 0.0
            else :
                self.grad += 1.0 * out.grad
        out._backward = _backward
        return out

    def backward(self) :
        def topological_order(root):
            L=[]
            visited = set()
            def visit(node) :
                if node not in visited :
                    visited.add(node)
                    for parent in node.hist :
                        visit(parent)
                    L.append(node)
            visit(root)
            return L
        L = topological_order(self)
        self.grad = 1.0
        for node in reversed(L) :
            node._backward()

def liste_to_Value(*liste) : #Permet de prendre n'importe quel nombre de liste en entrée
    for lst in liste :
        lst[:] = [Value(val) for val in lst]

random.seed(3)
def poids_biais(e, nc, s) : #e = nb entrée, nc = nb neurones cachés, s = nb sorties (marche que pour une seule couche de neurones cachés)
    W1 = [[Value(random.uniform(-1, 1)) for _ in range(e)] for _ in range(nc)]
    B1 = [Value(random.uniform(-1, 1)) for _ in range(nc)]
    W2 = [[Value(random.uniform(0.5, 1)) for _ in range(nc)] for _ in range(s)]
    B2 = [Value(random.uniform(-1, 1)) for _ in range(s)]
    return W1, B1, W2, B2

def neurone(x, w, b, activation = True): #Formule interieur d'un neurone, en entrée x , poid w et biais b, renvoie ReLU(x*w + b)
    z = Value(0.0)
    for i in range(len(x)):
        z += x[i] * w[i]
    z += b
    if activation :
        return z.relu()
    else :
        return z

def couche(x, W, B, a): #Renvoie le résultat de chacun des neurones cachés sous forme de liste
    n = []
    for i in range(len(W)) :     
        n.append(neurone(x, W[i], B[i], a))
    return n

def mlp(x, W1, B1, W2, B2): #Execute le réseaux de neurones, retourne la sortie finale (ici une couche cachée)
    h = couche(x, W1, B1, True)
    y = couche(h, W2, B2, False) 
    return y[0]

def maj(n, *liste):#prends le pas et les paramètre, transforme tt les liste en une belle liste unique, puis on fait la mise à jours des valeurs et on réinitialise le gradient
    parameters = []
    for lst in liste :
        for l in lst :
            if isinstance(l, Value) :
                parameters.append(l)
            else :
                parameters.extend(l)
     
    for p in parameters :
        p.data -= n * p.grad
        p.grad = 0
