import json
import time
import urllib.request
import os

with open('gbfs.json','r',encoding='utf-8') as file:
    data = json.load(file)
url = data['data']['en']['feeds'][2]["url"]

T = 5*60 #temps d'attente entre deux récupérations

req = urllib.request.Request(url,headers={"User-Agent": "Mozilla/5.0"})

os.makedirs('data', exist_ok=True)

delai_attente = 30
backoff = 60*60
i=1
while True:
    try:
        start = time.time()
        with urllib.request.urlopen(req,timeout=30) as response:
            info = response.read().decode("utf-8")
            print(i,"récup effectuées")
            i+=1
            with open('data/data.json', 'a') as file:
                file.write(json.dumps({'time':time.time(),'data':info})+"\n")
            end = time.time()
            time.sleep(T-(end-start))
        delai_attente = 30
    except Exception as e:
        print('erreur',time.ctime(), e)
        time.sleep(delai_attente)
        delai_attente = min(delai_attente*2, backoff)