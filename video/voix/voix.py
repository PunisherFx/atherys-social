"""python voix.py M1 : les phrases du script, une par fichier, + essai.wav"""
import sys,numpy as np,soundfile as sf
from supertonic import TTS
L=[('1a',"Ton squatte bloque toujours au même poids ?"),('1b',"Regarde ça."),
('2',"Un. Descends jusqu'à avoir les cuisses à l'horizontale."),
('3',"Deux. Garde les genoux dans l'axe des pieds."),
('4a',"Trois. Huit répétitions propres ?"),('4b',"La prochaine fois, ajoute deux kilos et demi."),
('5a',"Le plus dur, c'est de s'en souvenir."),('5b',"Atérisse retient tes séries, et te donne ta charge."),
('6',"Essaye-la, gratuitement, pendant trois jours. Le lien est en bio.")]
if __name__=='__main__':
    t=TTS(model='supertonic-3',model_dir='st3',intra_op_num_threads=1);import os
    for v in sys.argv[1:]:
        os.makedirs('v_'+v,exist_ok=True);S=[]
        for k,l in L:
            w=np.asarray(t.synthesize(l,t.get_voice_style(v),total_steps=12,speed=1.12,lang='fr')[0]).squeeze();i=np.where(abs(w)>.012)[0];w=w[max(0,i[0]-1300):i[-1]+2600];w=w/abs(w).max()*.85;sf.write(f'v_{v}/{k}.wav',w,44100);S+=[w,np.zeros(9000)];print(v,k,round(len(w)/44100,2),flush=True)
        sf.write(f'essai_{v}.wav',np.concatenate(S),44100)
