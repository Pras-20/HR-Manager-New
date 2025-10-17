from sentence_transformers import SentenceTransformer,util
import torch 
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import re 


model=SentenceTransformer('roberta-large-nli-mean-tokens')


def extract_keywords(text,top_n=10):



    jd_text = re.sub(r'[^a-zA-Z0-9\s]', '',text.lower())

    sentences=[s.strip() for s in re.split(r'[.!?]',jd_text) if len(s.strip())>3]

    vectorizer=TfidfVectorizer(stop_words='english')
    X=vectorizer.fit_transform(sentences)
    scores=np.asarray(X.sum(axis=0)).ravel()
    indices=scores.argsort()[::-1]
    features=np.array(vectorizer.get_feature_names_out())

    return features[indices][:top_n].tolist()



def compute_similarity(resume_text,jd_text):

    print(resume_text)
    print(jd_text)

    emd_resume=model.encode(resume_text,convert_to_tensor=True)
    emd_jd=model.encode(jd_text,convert_to_tensor=True)

    ## this will serve as our base score for now 
    base_score=util.pytorch_cos_sim(emd_resume,emd_jd).item()

    jd_keywords=extract_keywords(jd_text)
    resume_lower=resume_text.lower()

    keyword_hits=sum(1 for k in jd_keywords if k in resume_lower)

    key_density=keyword_hits/max(1,len(jd_keywords))

    final_score=(0.8*base_score)+(0.2*key_density)

    fit="Yes" if final_score >=0.65 else "No"

    return fit,round(final_score,3)
