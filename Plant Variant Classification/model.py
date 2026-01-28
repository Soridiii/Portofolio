#!/usr/bin/env python
# coding: utf-8

# ### Import Library & Data Loading

# In[1]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import  accuracy_score


# In[2]:


df = pd.read_csv('Data/Crop_recommendation.csv')
df.head()


# ### EDA

# **Pengecekan Informasi Dasar Dataset**

# In[3]:


df.info()


# **Insight :** dataset terdiri dari 2200 entri dan 8 kolom. Semua kolom tidak memiliki *missing values*, yang mengindikasikan dataset sudah bersih dari kekurangan data. Terdapat 4 kolom bertipe float64, 3 kolom bertipe int64, dan 1 kolom bertipe object (kolom 'label' sebagai target).

# **Analisis Statistik Deskriptif**
# 

# In[4]:


df.describe()


# **Insight :** rentang nilai yang bervariasi pada fitur-fitur numerik, yang konsisten dengan kebutuhan untuk standardisasi data di tahap selanjutnya.

# **Pengecekan Missing Values**

# In[5]:


df.isnull().sum()


# **Insight :** Tidak ditemukan adanya *missing values* di seluruh kolom dataset.

# **Pengecekan Duplikasi Data**

# In[6]:


df.duplicated().sum()


# **Hasil :** Tidak ditemukan adanya duplikasi baris data dalam dataset.

# #### Penanganan Outlier

# **Visualisasi Boxplot untuk Identifikasi Outlier**

# In[7]:


num_features = df.select_dtypes(include=[np.number]).columns
plt.figure(figsize=(20, 16))
for i, feature in enumerate(num_features):
    plt.subplot(3, 4, i + 1)
    sns.boxplot(x=df[feature])
    plt.title(feature)
plt.tight_layout()
plt.show()


# **Insight :** Dari boxplot, teridentifikasi adanya *outlier* pada beberapa fitur seperti N, P, K, temperature, humidity, ph, dan rainfall. *Outlier* ini akan ditangani pada tahap selanjutnya untuk menghindari dampak negatif pada kinerja model.

# **Penanganan outlier dengan metode IQR**

# In[8]:


# Menghitung Q1,Q3 dan IQR
Q1 = df[num_features].quantile(0.25)
Q3 = df[num_features].quantile(0.75)
IQR = Q3 - Q1

# Menghitung batas bawah dan batas atas
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

# Menghapus outlier
df = df[~((df[num_features] < lower_bound) | (df[num_features] > upper_bound)).any(axis=1)]

# Melihat Shape dataset setelah menghapus outlier
print("Shape dataset setelah menghapus outlier:", df.shape)


# **Insight :** Setelah *outlier* dihapus menggunakan metode IQR, jumlah baris data tereduksi dari 2200 menjadi 1768. Ini menunjukkan bahwa nilai-nilai *outlier* telah berhasil diatasi dan dataset tidak terlalu banyak kehilangan data yang berarti.

# #### Melihat Distribusi Data

# **Visualisasi Histogram untuk Melihat Distribusi Data**

# In[9]:


df.hist(figsize=(20, 16), bins=30)
plt.show()


# **Insight :** Histogram menunjukkan bahwa sebagian besar fitur memiliki distribusi yang beragam dan belum sepenuhnya terpusat, ada juga beberapa yang menunjukkan *skewness* atau rentang nilai yang lebar.

# **Visualisasi Rata-rata Suhu per Tanaman**

# In[10]:


temperature_label_data = df.groupby("label")["temperature"].mean().reset_index()

plt.figure(figsize=(10, 8))
sns.barplot(y="label", x="temperature",
            data=temperature_label_data)
plt.ylabel("Crops")
plt.title("Average Temperature for Crops")
plt.xlabel("Temperature")
plt.show()


# **Insight :** Grafik menunjukkan bahwa setiap jenis tanaman memiliki kebutuhan suhu yang berbeda. Misalnya, padi membutuhkan suhu yang lebih tinggi dibandingkan dengan kapas. Hal ini berarti suhu masih memiliki pengaruh walau tidak terlalu signifikan dengan jenis tanaman yang bisa ditanam

# **Visualisasi Rata-rata kelembaban tanah per Tanaman**

# In[11]:


humidity_label_data = df.groupby("label")["humidity"].mean().reset_index()

plt.figure(figsize=(10, 8))
sns.barplot(y="label", x="humidity",
            data=humidity_label_data)
plt.ylabel("Crops")
plt.title("Average Humidity for Crops")
plt.xlabel("Humidity")
plt.show()


# **Insight :** Grafik menunjukkan bahwa setiap jenis tanaman memiliki kebutuhan akan kelembaban tanah yang beragam. Misalnya, tanaman buncis rata-rata memiliki kebutuhan yang rendah terhadap kelembaban tanah. Hal ini berarti kelembaban tanah memiliki pengaruh yang lumayan besar terhadap kecocokan tanah dengan jenis tanaman yang bisa ditanam

# **Visualisasi Rata-rata pH per Tanaman**

# In[12]:


ph_label_data = df.groupby("label")["ph"].mean().reset_index()

plt.figure(figsize=(10, 8))
sns.barplot(y="label", x="ph",
            data=ph_label_data)
plt.ylabel("Crops")
plt.title("Average Ph for Crops")
plt.xlabel("Ph")
plt.show()


# **Insight :** Grafik menunjukkan bahwa setiap jenis tanaman memiliki kebutuhan akan keasaman tanah yang tidak terlalu berbeda. Asalkan tanah memiliki keasaman yang netral dan mendekati ke arah asam tanaman masih bisa ditanam. Hal ini berarti keasaman pada tanah tidak memiliki pengaruh  dengan jenis tanaman yang bisa ditanam

# **Visualisasi Rata-rata Nutrisi yang diperlukan per Tanaman**

# In[13]:


group_npk = df.groupby("label")[["N", "P", "K"]].mean().reset_index()
melted = group_npk.melt(id_vars="label", value_vars=[
                        "N", "P", "K"], var_name="Nutrient", value_name="Mean Value")

plt.figure(figsize=(10, 6))
sns.barplot(x="label", y="Mean Value", hue="Nutrient",
            data=melted, palette="Set1")
plt.title("Measure of N, P, K Levels per Crops")
plt.ylabel("Mean Value")
plt.xlabel("Crops")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


# **Insight :** Grafik menunjukkan bahwa setiap jenis tanaman memiliki kebutuhan akan nutrisi awal pada tanah yang sangat berbeda. Ada yang memerlukan kandungan nitrogen yang sangat tinggi dan kalium yang rendah seperti pada kapas yang tidak sama dengan jenis tanaman lain. Hal ini berarti kondisi nutrisi awal pada tanah memiliki pengaruh walau yang sangat signifikan dengan jenis tanaman yang bisa ditanam

# ### Preprocessing data

# **Pemisahan Fitur dan Target, serta Pembagian Data Latih dan Data Uji**

# In[14]:


# Memisahkan data menjadi fitur dan target
X = df.drop("label", axis=1)
y = df["label"]

# Melakukan pembagian data menjadi data latih dan data uji
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)


# **Insight :** Pembagian dataset dengan proporsi 8:2 dilakukan mengingat jumlah data yang tidak terlalu banyak hanya sekitar 1700 data. hal ini dilakukan agar model masih bisa belajar dengan baik lewat data yang ada dan masih bisa di tes dengan data tidak terlalu sedikit

# **Standardisasi Data**

# In[15]:


scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)


# Standardisasi dilakukan pada fitur-fitur numerik menggunakan `StandardScaler`. Proses ini mengubah skala data sehingga memiliki rata-rata nol dan varian satu, memastikan semua fitur berkontribusi secara proporsional pada proses pelatihan model. Hal ini dilakukan agar algoritma berbasis jarak atau gradien seperti KNN akan bekerja secara optimal.

# ### Modelling

# **Model 1 : Random Forest Classifier**

# In[16]:


rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model = rf.fit(X_train, y_train)


# * **Cara Kerja**: *Random Forest* adalah algoritma *ensemble* yang membangun banyak pohon keputusan selama proses pelatihan. Setiap pohon dilatih pada subset data yang dipilih secara acak (*bootstrap aggregating*), dan pada tahap prediksi, hasil dari setiap pohon digabungkan (dengan *voting* mayoritas untuk klasifikasi) untuk menghasilkan *output* akhir. Pendekatan ini bertujuan untuk mengurangi *overfitting* dan meningkatkan generalisasi model.
# * **Parameter**: Model diinisialisasi dengan `n_estimators=100`, yang menunjukkan bahwa 100 pohon keputusan akan dibangun dalam *forest*. `random_state=42` diatur untuk memastikan hasil yang dapat direproduksi.
# * **Kelebihan/Kekurangan**: *Random Forest* dikenal karena akurasinya yang tinggi dan kemampuannya menangani *overfitting* dengan baik, serta bekerja efektif pada dataset besar. Namun, model ini dapat menjadi kompleks dan memerlukan sumber daya komputasi yang lebih besar dibandingkan model yang lebih sederhana.

# **Model 2 : Logistic Regression**

# In[17]:


lr = LogisticRegression(max_iter=100, random_state=42)
lr_model = lr.fit(X_train, y_train)


# * **Cara Kerja**: *Logistic Regression* adalah algoritma klasifikasi linear yang menggunakan fungsi logistik (*sigmoid function*) untuk memodelkan probabilitas suatu kelas. Algoritma ini memetakan setiap fitur masukan ke probabilitas keluaran antara 0 dan 1, kemudian mengklasifikasikannya berdasarkan ambang batas.
# * **Parameter**: Model diinisialisasi dengan `max_iter=100`, yang merupakan jumlah iterasi maksimum untuk konvergensi algoritma. `random_state=42` juga diatur untuk reproduktifitas.
# * **Kelebihan/Kekurangan**: *Logistic Regression* merupakan model yang sederhana, cepat, dan relatif mudah diinterpretasikan. Algoritma ini cocok untuk masalah klasifikasi biner dan dapat diperluas untuk klasifikasi multi-kelas. Namun, kurang efektif pada dataset yang sangat kompleks atau memiliki hubungan non-linear antar fitur.

# **Model 3 : K-Nearest Neighbors (KNN)**

# In[18]:


knn = KNeighborsClassifier(n_neighbors=5)
knn_model = knn.fit(X_train, y_train)


# * **Cara Kerja**: KNN adalah algoritma klasifikasi non-parametrik yang melakukan prediksi berdasarkan kedekatan dengan titik data di *training set*. Untuk mengklasifikasikan titik data baru, algoritma ini mencari $K$ tetangga terdekat di *training set* (berdasarkan metrik jarak) dan menetapkan kelas yang paling umum di antara tetangga-tetangga tersebut sebagai kelas prediksi.
# * **Parameter**: Model diinisialisasi dengan `n_neighbors=5`, yang berarti algoritma akan mempertimbangkan 5 tetangga terdekat untuk melakukan prediksi.
# * **Kelebihan/Kekurangan**: KNN adalah model yang sederhana dan intuitif, serta tidak membuat asumsi tentang distribusi data. Meskipun demikian, model ini dapat menjadi lambat pada dataset yang sangat besar karena memerlukan perhitungan jarak ke semua titik data saat prediksi, serta sensitif terhadap skala fitur (meskipun telah ditangani melalui standardisasi data).

# ### Evaluasi

# In[19]:


# Membuat dataframe untuk menyimpan hasil evaluasi
result = pd.DataFrame(columns=['Akurasi Train Set', 'Akurasi Test Set'],
                      index=['Random Forest', 'Logistic Regression', 'K-Nearest Neighbors'])

model_dict = {
    'Random Forest': rf_model,
    'Logistic Regression': lr_model,
    'K-Nearest Neighbors': knn_model
}

for model_name, model in model_dict.items():
    result.loc[model_name, 'Akurasi Train Set'] = accuracy_score(y_train, model.predict(X_train))
    result.loc[model_name, 'Akurasi Test Set'] = accuracy_score(y_test, model.predict(X_test))

result


# **Insight :** Dari hasil evaluasi, model Random Forest menunjukkan kinerja terbaik dengan akurasi tertinggi pada test set (sekitar 0.9887), dibandingkan dengan Logistic Regression dan K-Nearest Neighbors (masing-masing sekitar 0.9576). Akurasi training set Random Forest adalah 1.0, sedangkan akurasi test set yang sangat tinggi dan tidak jauh berbeda menunjukkan bahwa model ini memiliki kemampuan generalisasi yang sangat baik. Hal ini mengindikasikan bahwa model berhasil mempelajari pola data dengan baik tanpa mengalami overfitting yang signifikan.
