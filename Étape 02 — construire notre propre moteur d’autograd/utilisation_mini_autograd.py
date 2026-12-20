from mini_autograd import Value, mlp, liste_to_Value, poids_biais, maj
import random

x = [-2, -1, 0, 1, 2, 12, -10, 6, -10, -5, 22, -17, -8]
y_targ = [abs(val) for val in x]
entree = 1
neurones_cachés = 2
sortie = 1
n = 0.0001

liste_to_Value(x, y_targ)
W1, B1, W2, B2 = poids_biais(entree, neurones_cachés, sortie)

def execution(nb, n, x, y_targ):
    for _ in range(nb) :        
        L_tot = Value(0.0)
        y_pred = [mlp([x[i]], W1, B1, W2, B2) for i in range(len(x))]
        for i in range(len(x)) :
            L_tot = (y_pred[i] - y_targ[i])**2 + L_tot 
        L = Value(1/len(x)) * L_tot
        print(f"Iteration {_} : loss = {L.data}")    
        L.backward()
        maj(n, W1, B1, W2, B2)
    print(f"la loss finale est de {L.data}")

execution(10, n, x, y_targ)

for xi, yi in zip(x, y_targ):
    prediction = mlp([xi], W1, B1, W2, B2)
    print(xi.data, yi.data, prediction.data)

x_test = [-3, -1.5, -0.5, 0.5, 1.5, 30]

for val in x_test:
    prediction = mlp([Value(val)], W1, B1, W2, B2)
    print(f"x={val}, prédiction={prediction.data}, cible={abs(val)}, différence = {abs(prediction.data-abs(val))}")