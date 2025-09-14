
from bs4 import BeautifulSoup
from tqdm import tqdm
import requests
import pandas as pd
import streamlit as st


def parseRSS(url):
    resp=requests.get(url)
    soup = BeautifulSoup(resp.content, features="xml")
    soup.prettify()
    items = soup.findAll('item')

    news_items = []
    for item in items:
        news_item={}
        news_item['title']=item.title.text

        if item.description:

            description_content = BeautifulSoup(item.description.text, "html.parser")

            # Remove the img tag
            img_tag = description_content.find("img")
            if img_tag:
                img_tag.decompose()

            description_content = str(description_content)
            

        # Assuming you want to keep the rest of the content as HTML
        news_item["description"] = description_content
        news_item['link']=item.link.text
        news_item['pubDate']=item.pubDate.text
        news_items.append(news_item)
     
  

    


    data=pd.DataFrame(news_items,columns=['title','link','description', 'pubDate'])
    return data