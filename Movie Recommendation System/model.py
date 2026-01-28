#!/usr/bin/env python
# coding: utf-8

# ### Import Library & Data Loading

# In[1]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


# In[2]:


# Muat dataset
movies_df = pd.read_csv('movies.csv')
ratings_df = pd.read_csv('ratings.csv')


# In[3]:


movies_df.head()


# In[7]:


ratings_df.head()


# ### Data Understanding

# #### Dataset Movies

# **Pengecekan Informasi dasar dataset**

# In[4]:


movies_df.info()


# Insight: Dalam dataset ini terdapat 3 fitur yiatu movieID, title, dan genres yang mencerminkan karakterisitik dari film tersebut. tidak terdapat null atau data kosong dari film. movieId bersifat int dan judul beserta genrenya merupakan kategorikal

# **Pengecekan duplikasi data**

# In[5]:


movies_df.duplicated('title').sum()


# Insight: Terdapat 5 judul film terduplikasi

# In[6]:


duplicated_movie_rows = movies_df[movies_df['title'].duplicated(keep=False)]
duplicated_movie_rows.sort_values('title')


# insight: dari 5 duplikasi judul, yang membedakan hanya dari genre. terdapat genre yang lebih lengkap dibandingkan dengan yang satunya sehingga judul yang memiliki genre yang tidak lengkap bisa dihapus

# #### Rating Dataset

# **Pengecekan Informasi Dasar**

# In[8]:


ratings_df.info()


# Insight: Terdapat 4 fitur dengan semuanya merupakan numerikal dan untuk rating bersifat float. timestamp tidak perlu diubah karena tidak digunakan pada pemodelan nanti

# In[9]:


print('Jumlah data profil pengguna: ', len(ratings_df.userId.unique()))
print('Jumlah data penilaian film: ', len(ratings_df.movieId.unique()))


# Insight: dataset ratings memiliki 100.836 rows yang tidak null. dalam dataset ini terdapat 610 unique user yang tiap usernya bisa memberikan rating ke lebih dari 1 film.

# **Pengecekan Duplikasi Data**

# In[10]:


ratings_df.duplicated().sum()


# Insight: Tidak terdapat data yang terduplikasi

# ### Data Preparation

# **Menghapus duplikasi data**

# In[11]:


# Membuat kolom baru untuk menyimpan jumlah genre pada masing masing film
movies_df['genre_count'] = movies_df['genres'].apply(lambda x: len(x.split('|')) if x else 0)

# Mengurutkan Dataframe
movies_df = movies_df.sort_values(by='genre_count', ascending=False)

# Menghapus duplikasi data
movies_df.drop_duplicates(subset='title', keep='first', inplace=True)
movies_df.drop('genre_count', axis=1, inplace=True)

# Reset index berdasarkan id
movies_df = movies_df.sort_values(by='movieId').reset_index(drop=True)

# verifikasi penghapusan duplikasi data
movies_df.duplicated('title').sum()


# duplikasi data dihapus dengan memisahkan genre menjadi list, dan list genre paling banyak akan disimpan

# In[12]:


movies_df


# **Merging Dataset**

# In[13]:


merged_df = pd.merge(ratings_df, movies_df, on='movieId')
merged_df


# kedua dataset digabungkan untuk mempermudah proses pembuatan sistem rekomendasi dengan melihat dari movieId yang sama

# **Memisahkan Genre yang bersifat multi label**

# In[14]:


# Memisahkan genres berdasarkan '|'
merged_df['genres'] = merged_df['genres'].apply(lambda x: x.split('|'))

# One-hot encoding genres
mlb = MultiLabelBinarizer()
genre_matrix = pd.DataFrame(mlb.fit_transform(merged_df['genres']),
                            columns=mlb.classes_,
                            index=merged_df.index)

# Menggabungkan genre_matrix dengan merged_df
merged_df = pd.concat([merged_df, genre_matrix], axis=1)

# Drop kolom genre aslinya yang sudah tidak diperlukan
merged_df = merged_df.drop(columns=['genres'])
merged_df


# Genre dipisahkan dengan multi label binarizer

# ### Modelling

# #### Content-Based Filtering

# **Membuat Pairwise Matrix**

# In[15]:


# Mengambil film dan genre dengan sifat unique
genre_features = merged_df.drop_duplicates(subset='movieId')[
    ['movieId', 'title'] + list(mlb.classes_)
].reset_index(drop=True)

# Membuat Pairwise matrix berdasarkan kesamaan genre film dengan cosine similiarity
genre_matrix = genre_features.drop(columns=['movieId', 'title']).values
cosine_sim = cosine_similarity(genre_matrix)


# pairwise matrix dibuat dengan menggunakan cosine similiarity untuk melihat kesamaan pada film melalui genre

# **Membuat Fungsi untuk Content Based Filtering yang Menampilkan Top-n film Berdasarkan Genre**

# In[46]:


def recommend_by_movie(movie_title, top_n=5):
    # Cari index dari film
    idx = genre_features[genre_features['title'] == movie_title].index[0]

    # Ambil skor similarity
    sim_scores = list(enumerate(cosine_sim[idx]))

    # Urutkan berdasarkan skor similarity (abaikan diri sendiri)
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:top_n+1]

    # Ambil indeks dan tampilkan judul film mirip
    movie_indices = [i[0] for i in sim_scores]
    # Ambil movieId dari genre_features
    movie_ids = genre_features.iloc[movie_indices]['movieId'].values
    # Ambil title dan genres dari movies_df
    return movies_df[movies_df['movieId'].isin(movie_ids)][['movieId','title', 'genres']].reset_index(drop=True)


# fungsi ini akan mencari film dengan skor similarity terbaik, hal ini menganggap bahwa film itu memiliki genre yang sama

# **Menampilkan Rekomendasi**

# In[45]:


recommend_by_movie("Toy Story (1995)")


# pada contoh ini, content-based filtering dilakukan dengan mengambil contoh film toy story. hasil yang dikeluarkan pun sesuai dengan menampilkan film yang memiliki genre serupa

# ### Collaborative filterring

# **Persiapan Data Untuk Collaborative Filtering**

# In[18]:


# Encode userId dan movieId

ratings_df['user'] = ratings_df['userId'].astype('category').cat.codes.values
ratings_df['movie'] = ratings_df['movieId'].astype('category').cat.codes.values


# In[19]:


# Memisahkan antara fitur dengan target
x = ratings_df[['user', 'movie']].values
y = ratings_df['rating'].values

# Splitting data dengan rasio 6:2:2 untuk training, validating dan testing
x_train, x_temp, y_train, y_temp = train_test_split(x, y, test_size=0.4, random_state=42)

x_val, x_test, y_val, y_test = train_test_split(x_temp, y_temp, test_size=0.5, random_state=42)


# model akan ditraining dengan x sebagai fitur yaitu user dan movienya dengan targetnya yaitu rating. splitting dilakukan dengan membagi rasio 6:2:2 untuk train, validate, dan test

# **Menyiapkan Model RecommenderNet**

# In[20]:


#Melakukan penyesuaian terhadap RecommenderNet dari keras
class RecommenderNet(keras.Model):
    def __init__(self, num_users, num_movies, embedding_size=50, **kwargs):
        super().__init__(**kwargs)
        self.user_embedding = layers.Embedding(
            num_users, embedding_size, embeddings_regularizer=keras.regularizers.l2(1e-6)
        )
        self.movie_embedding = layers.Embedding(
            num_movies, embedding_size, embeddings_regularizer=keras.regularizers.l2(1e-6)
        )
        self.dot = layers.Dot(axes=1)

    def call(self, inputs):
        user_vector = self.user_embedding(inputs[:, 0])
        movie_vector = self.movie_embedding(inputs[:, 1])
        return self.dot([user_vector, movie_vector])


# RecommenderNet digunakan dan disesuaikan dengan input yang akan dimasukan

# In[21]:


num_users = ratings_df['user'].nunique()
num_movies = ratings_df['movie'].nunique()

model = RecommenderNet(num_users, num_movies)
model.compile(optimizer='adam',
              loss='mse',
              metrics=[tf.keras.metrics.RootMeanSquaredError()])


# model di compile dengan menggonakan optimizer adam, lalu MSE sebagai loss function dan RMSE sebagai metrik pengukur evaluasi

# **Melatih Model**

# In[22]:


history = model.fit(x_train,
                    y_train,
                    batch_size=64,
                    epochs=10,
                    verbose=1,
                    validation_data=(x_val, y_val)
)


# Model dilatih sebanyak 10 epoch dengan batch_size sebanyak 64

# **Hasil Pelatihan Model**

# In[23]:


# Menampilkan loss model dengan MSE dan juga hasil RMSE
plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.plot(history.history['loss'], label='Train Loss')
plt.plot(history.history['val_loss'], label='Val Loss')
plt.title('MSE Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(history.history['root_mean_squared_error'], label='Train RMSE')
plt.plot(history.history['val_root_mean_squared_error'], label='Val RMSE')
plt.title('Root Mean Squared Error')
plt.xlabel('Epoch')
plt.ylabel('RMSE')
plt.legend()

plt.tight_layout()
plt.show()


# model dapat ditraining dengan baik dengan nilai validating dan training masih berbanding lurus, sehingga dapat disimpulkan tidak terjadi overfitting

# **Membuat Fungsi yang menampilkan rekomendasi berdasarkan rating yang diberikan user**

# In[24]:


def recommend_movies_for_user(user_id_original, model, ratings, movies, top_n=10):
    user_id = ratings_df[ratings_df['userId'] == user_id_original]['user'].values[0]
    all_movie_ids = ratings_df['movie'].unique()
    rated_movies = ratings_df[ratings_df['user'] == user_id]['movie'].values
    unseen_movie_ids = np.setdiff1d(all_movie_ids, rated_movies)

    user_input = np.array([[user_id, movie_id] for movie_id in unseen_movie_ids])
    predicted_ratings = model.predict(user_input, verbose=0).flatten()
    top_indices = predicted_ratings.argsort()[-top_n:][::-1]
    top_movie_ids = unseen_movie_ids[top_indices]

    movie_id_map = ratings_df[['movie', 'movieId']].drop_duplicates().set_index('movie')['movieId'].to_dict()
    recommended_movie_ids = [movie_id_map[m] for m in top_movie_ids]

    return movies[movies['movieId'].isin(recommended_movie_ids)][['movieId', 'title']]


# fungsi dibuat dengan menampilkan film yang kira kira akan diberikan rating tertinggi oleh user

# **Menampilkan Rekomendasi Film**

# In[36]:


recommendations = recommend_movies_for_user(user_id_original=1, model=model, ratings=ratings_df, movies=movies_df, top_n=10)
print("Top-10 Rekomendasi untuk User 1:")
print(recommendations)


# ### Evaluasi Model

# #### Content-Based Filtering

# In[57]:


def evaluate_genre_match(reference_title, recommendations_df, movies_df):
    # Ambil genre dari film acuan
    ref_genres_str = movies_df[movies_df['title'] == reference_title]['genres'].values
    if len(ref_genres_str) == 0:
        return f"Judul film '{reference_title}' tidak ditemukan."
    
    ref_genres = set(ref_genres_str[0].split('|'))

    match_counts = []
    for title in recommendations_df['title']:
        rec_genres_str = movies_df[movies_df['title'] == title]['genres'].values
        if len(rec_genres_str) == 0:
            continue
        rec_genres = set(rec_genres_str[0].split('|'))
        
        # Hitung berapa genre yang cocok
        matches = ref_genres.intersection(rec_genres)
        match_ratio = len(matches) / len(ref_genres) if len(ref_genres) > 0 else 0
        match_counts.append(match_ratio)

    # Nilai evaluasi: rata-rata proporsi genre yang cocok
    avg_genre_match = round(sum(match_counts) / len(match_counts), 4) if match_counts else 0
    return {
        'film_referensi': reference_title,
        'Precision': avg_genre_match
    }


# fungsi ini digunakan untuk mengukur angka precission pada sistem rekomendasi dengan content-based filtering. fungsi ini akan menghitung film yang direkomendasikan/film yang cocok berdasarkan genre. semakin cocok maka akan mendekati nilai 1

# In[47]:


recommend_by_movie("Toy Story (1995)")


# In[58]:


recommended = recommend_by_movie("Toy Story (1995)", top_n=5)  # Fungsi dari CBF sebelumnya
evaluation = evaluate_genre_match("Toy Story (1995)", recommended, movies_df)
print(evaluation)


# hasil didapatkan bahwa precision untuk referensi bernilai 1 yang artinya film yang direkomendasikan semuanya memiliki genre yang mirip. hal ini berarti model berhasil merekomendasikan film dengan sesuai

# #### Collaborative Filtering

# In[26]:


y_pred = model.predict(x_test).flatten()
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)

print(f"RMSE: {rmse:.4f}")
print(f"MAE : {mae:.4f}")


# Nilai RMSE dan MAE yang relatif rendah menunjukkan bahwa model memiliki presisi yang cukup baik dalam memprediksi rating film. Ini berarti model dapat memprediksi seberapa besar kemungkinan seorang pengguna akan menyukai sebuah film dengan tingkat kesalahan rata-rata sekitar 0.83 rating poin.
