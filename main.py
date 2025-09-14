import streamlit as st
import pandas as pd
import numpy as np
from sklearn.feature_extraction import text
from sklearn.metrics.pairwise import cosine_similarity
import plotly.express as px
import plotly.graph_objects as go
from sklearn.feature_extraction.text import TfidfVectorizer
from fuzzywuzzy import fuzz
from fuzzywuzzy import process
import account
from streamlit_option_menu import option_menu
from sklearn.metrics.pairwise import linear_kernel
import base64
from parseRSS import parseRSS
from firebase_admin import firestore





@st.cache_data
def get_image_as_base64(file):
    with open(file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

img=get_image_as_base64("./images/whitebg.jfif")
page_bg_img=f"""
<style>
.stApp {{
background-image:url("data:image/png;base64,{img}");
background-size:cover;
}}
<style/>
"""

st.markdown(page_bg_img, unsafe_allow_html=True)

def get_important_features(data):
        important_features=[]
        for i in range (0,data.shape[0]):
            important_features.append(data['title'][i]+ ''+data['link'][i]+ ''+data['description'][i])
        return important_features

if 'db' not in st.session_state:
     st.session_state.db=''
     
db=firestore.client()
st.session_state.db=db

# Create a random DataFrame and display it




selected=option_menu(
    menu_title=None,
    options=["Search", "Saved stories", "Account"],
    orientation="horizontal",
)
if selected =="Search":

    choice=st.selectbox(label="choose category", options=["tech", "sports", "business"])
    st.write('You selected:', choice)

    if choice == "tech":
        data=parseRSS('https://rss.app/feeds/6BJraU9Ff0IeqC3c.xml')
    elif choice == "sports":
        data=parseRSS('https://rss.app/feeds/gG8cdlMkSCCQeYfy.xml')
    elif choice == "business":
        data=parseRSS("https://rss.app/feeds/qYEIAK4I1h43dPec.xml")

    # data.style.set_properties(**{'background-color': 'black',
    #                            'color': 'green'})
    




    #creating a column to hold the combined strings
    data['important_features']=get_important_features(data)

    


    tfidf = text.TfidfVectorizer( stop_words="english")
    tfidf_matrix = tfidf.fit_transform(data['important_features'])



    cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)


    def news_recommendation2(Title, cosine_sim=cosine_sim):
        indices = pd.Series(data.index,data['title']).drop_duplicates()
        index = indices[indices.index.str.contains(Title)]
        if index.empty:
            indices = pd.Series(data.index,data['important_features']).drop_duplicates()

            index = indices[indices.index.str.contains(Title)]
            
            if index.empty:
                
                Title=Title.lower()
                lowIndices = indices.copy()
            
                lowIndices.index = lowIndices.index.str.lower()
            

                index = lowIndices[lowIndices.index.str.contains(Title)]
                if index.empty:
                    
                    newslink = data[['title', 'link']]
                    recommend = newslink
                 
                else:
                    newslink = data[['title', 'link']]
                    for j in index:
                    
                        similarity_scores = list(enumerate(cosine_sim[j]))
                        
                        similarity_scores = sorted(similarity_scores,key=lambda x: x[1],reverse=True)
                        similarity_scores = similarity_scores[0:50]
                        
                        newsindices = [i[0] for i in similarity_scores]
                        recommend = newslink.iloc[newsindices]
                  
                
                    return recommend
            else:
                newslink = data[['title', 'link']]
                
                for j in index:
                
                    similarity_scores = list(enumerate(cosine_sim[j]))
                    
                    similarity_scores = sorted(similarity_scores,key=lambda x: x[1],reverse=True)
                    similarity_scores = similarity_scores[0:50]
                    
                    newsindices = [i[0] for i in similarity_scores]
                    recommend = newslink.iloc[newsindices]
                return recommend
                
        else:
                newslink = data[['title', 'link']]
                
                for j in index:
                
                    similarity_scores = list(enumerate(cosine_sim[j]))
                    
                    similarity_scores = sorted(similarity_scores,key=lambda x: x[1],reverse=True)
                    similarity_scores = similarity_scores[0:50]
                    
                    newsindices = [i[0] for i in similarity_scores]
                    recommend = newslink.iloc[newsindices]        
                  
                return recommend
        
    def addStory(title,link):
        new_row = {'title': title, 'link': link}
        st.session_state['story_list'].loc[len(st.session_state['story_list'])] = new_row






    entered_title = st.text_input("Enter:")

    is_clicked = st.button(label="Recommend")


   
    st.write("Recommendations:")
    recommendations2 = news_recommendation2(entered_title)
    
    if recommendations2 is None:
        st.write('no recs')
    else:
        i=0
        for index, row in recommendations2.iterrows():
            
            title=row['title']
            link = row['link']
            st.markdown(f"[{title}]({link})")
            if st.button(label="Add", key=i):

                if st.session_state.username=='':
                     st.write('Must be logged in')
                else:
                   info =db.collection('Stories').document(st.session_state.username).get()
                   if info.exists:
                        info = info.to_dict()
                        if 'Stories' in info.keys():
                             pos=db.collection('Stories').document(st.session_state.username)
                             pos.update({u'Stories': firestore.ArrayUnion([u'{}'.format([{'title':title,'link':link}])])})
                             st.success('Story added!')
                            

                        else:
                            data={u"Stories":firestore.ArrayUnion([u'{}'.format([{'title':title,'link':link}])]),'Username':st.session_state.username}
                            db.collection('Stories').document(st.session_state.username).set(data) 
                            st.success('Story added!')
                   else:
                        data={u"Stories":firestore.ArrayUnion([u'{}'.format([{'title':title,'link':link}])]),'Username':st.session_state.username}
                        db.collection('Stories').document(st.session_state.username).set(data) 
                        st.success('Story added!')

                
        
            i=i+1
            st.write("  \n")
            st.write("  \n")

if selected=='Saved stories':
    try:
        st.title(st.session_state['username'] + ' s saved stories' )

            
        result = db.collection('Stories').document(st.session_state['username']).get()
        r=result.to_dict()
        
        content = r["Stories"]
     
        def delete_post(k):
            c=int(k)
            h=content[c]
            try:
                db.collection('Stories').document(st.session_state['username']).update({"Stories": firestore.ArrayRemove([h])})
                st.success('Story deleted')
            except:
                st.write('Something went wrong..')
        
        for c in range(len(content)-1,-1,-1):
            st.markdown(content[c])
            st.button('Delete Story', on_click=delete_post, args=([c] ), key=c)  

    except:
        if st.session_state.username=='':
            st.text('Please Login first') 


if selected =="Account":

      account.app()           








    


      
  
   




