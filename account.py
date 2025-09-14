import streamlit as st
import firebase_admin


from firebase_admin import credentials
from firebase_admin import auth



cred=credentials.Certificate('news-recommendation-487ae-fc5507e4530e.json')
firebase_admin.initialize_app(cred)


def app():
  st.write("login or create an account so you can store your favourite news stories in a personal database to be viewed later. ")
  
  if 'username' not in st.session_state:
      st.session_state.username=''
  if 'useremail' not in st.session_state:
      st.session_state.useremail=''

  def f():
    try:
        user=auth.get_user_by_email(email)
        #print(user.uid)
        st.session_state.username=user.uid
        st.session_state.useremail=user.email
        st.session_state.signedout=True
        st.session_state.signout=True
        st.success("you are logged in ")


    except:
       st.warning('Login failed')
  def t():
       st.session_state.signout=False
       st.session_state.signedout=False
       st.session_state.username=''
  if 'signedout' not in st.session_state:
      st.session_state.signedout=False
  if 'signout' not in st.session_state:
      st.session_state.signout=False   
  if not st.session_state['signedout']:
      choice=st.selectbox('Login/Signup', ['Login','Sign up'])
      if choice =='Login':
                email=st.text_input("Email Adress")
                password=st.text_input('Password', type='password')
                st.button('Login', on_click=f)


      else:
                email=st.text_input('Email Address')
                password=st.text_input('Password', type='password')
                username=st.text_input('Enter Username')
                if st.button('Create account'):
                    user = auth.create_user(email=email,password=password, uid=username)
                    st.success("Account created")
                    st.markdown("Please login with email and password")
  if st.session_state.signout:
       st.text('Username: ' + st.session_state.username)
       st.text('Email id: ' +st.session_state.useremail)
       st.button('Sign out', on_click=t)