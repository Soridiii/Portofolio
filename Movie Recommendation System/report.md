# Laporan Proyek Machine Learning - Muhammad Lutfi Salinggih

## Project Overview

Sistem rekomendasi telah menjadi bagian penting dalam banyak platform digital seperti Netflix, Amazon, dan YouTube, karena dapat membantu pengguna menemukan item yang relevan dari sejumlah besar pilihan yang tersedia. Dalam konteks ini, proyek ini bertujuan untuk membangun sistem rekomendasi film berdasarkan data historis rating pengguna terhadap film. Dataset yang digunakan bersumber dari Kaggle dan dapat diakses melalui tautan berikut: [Kaggle Movie Recommender Dataset](https://www.kaggle.com/datasets/gargmanas/movierecommenderdataset/data).

Masalah yang diangkat adalah bagaimana mempersonalisasi rekomendasi film untuk pengguna agar pengalaman menonton menjadi lebih menyenangkan dan efisien. Dengan menggabungkan pendekatan Content-Based Filtering dan Collaborative Filtering, sistem rekomendasi dapat memberikan saran yang lebih akurat berdasarkan preferensi individu maupun pola perilaku pengguna lain yang serupa.

Penelitian sebelumnya menunjukkan bahwa pendekatan hibrida yang menggabungkan konten dan kolaborasi memberikan hasil yang lebih baik dibandingkan pendekatan tunggal [1]. Sistem rekomendasi berbasis deep learning seperti neural collaborative filtering juga telah terbukti unggul dalam menangkap interaksi non-linear antara pengguna dan item[2].

**Referensi:**

[1] G. Adomavicius and A. Tuzhilin, "Toward the next generation of recommender systems: A survey of the state-of-the-art and possible extensions," IEEE Transactions on Knowledge and Data Engineering, vol. 17, no. 6, pp. 734-749, Jun. 2005.

[2] X. He, L. Liao, H. Zhang, L. Nie, X. Hu and T. Chua, "Neural Collaborative Filtering," in Proceedings of the 26th International Conference on World Wide Web (WWW '17), 2017, pp. 173-182.

## Business Understanding

### Problem Statements

* Bagaimana cara merekomendasikan film kepada pengguna berdasarkan konten film yang telah disukai sebelumnya?
* Bagaimana memanfaatkan interaksi antar pengguna untuk meningkatkan akurasi rekomendasi?

### Goals

* Menghasilkan sistem rekomendasi menggunakan Content-Based Filtering untuk menyarankan film dengan karakteristik serupa.
* Mengembangkan sistem rekomendasi menggunakan Collaborative Filtering untuk memanfaatkan pola rating dari pengguna lain.

### Solution Statements

* Menerapkan pendekatan Content-Based Filtering berbasis genre film untuk menemukan film yang mirip.
* Mengimplementasikan Collaborative Filtering berbasis model deep learning RecommenderNet untuk memprediksi rating.

## Data Understanding

Dataset yang digunakan bersumber dari Kaggle dan dapat diakses melalui tautan berikut: [Kaggle Movie Recommender Dataset](https://www.kaggle.com/datasets/gargmanas/movierecommenderdataset/data). Dataset ini terdiri dari dua file utama:

1.  **movies.csv**: berisi informasi mengenai film dengan fitur:
    * `movieId`: ID unik film.
    * `title`: judul film.
    * `genres`: daftar genre film yang dipisahkan oleh karakter '|'.
2.  **ratings.csv**: berisi informasi rating yang diberikan oleh pengguna dengan fitur:
    * `userId`: ID unik pengguna.
    * `movieId`: ID film yang dirating.
    * `rating`: nilai rating (0.5 hingga 5.0).
    * `timestamp`: waktu rating diberikan.

Beberapa teknik dilakukan untuk mendapatkan beberapa insight untuk menentukan hal yang perlu dilakukan saat proses pemodelan nantinya. Teknik seperti melihat karakteristik dari dataset digunakan seperti melihat duplikasi, jumlah entry didalamnya, unique values didalamnya. oleh karena itu didapatkan insight seperti berikut:

* **movies.csv**:
    * Jumlah entri: 9.742 film.
    * Tidak terdapat nilai null atau data kosong pada kolom-kolomnya.
    * Terdapat 5 duplikasi judul film, namun yang membedakan adalah genre yang lebih lengkap pada salah satu entri duplikatnya.
* **ratings.csv**:
    * Jumlah entri: 100.836 interaksi rating.
    * Tidak terdapat nilai null atau data kosong pada kolom-kolomnya.
    * Terdapat 610 pengguna unik (`userId`).
    * Terdapat 9.724 film unik yang diberi rating (`movieId`).
    * Tidak terdapat duplikasi data pada dataset ini.

## Data Preparation

Beberapa langkah data preparation yang dilakukan antara lain:

1.  **Menghapus Duplikasi Data pada `movies.csv`**:
    * **Teknik**: Mengidentifikasi dan menghapus baris duplikat berdasarkan kolom `title`. Untuk menangani duplikasi judul yang memiliki genre berbeda, baris dengan jumlah genre terbanyak dipertahankan.
    * **Proses**:
        * Dibuat kolom sementara `genre_count` untuk menghitung jumlah genre pada setiap film.
        * Data diurutkan berdasarkan `genre_count` secara menurun.
        * Duplikasi pada kolom `title` dihapus, hanya menyimpan baris pertama (yang memiliki jumlah genre terbanyak karena sudah diurutkan).
        * Kolom `genre_count` kemudian dihapus.
        * Indeks direset dan diurutkan kembali berdasarkan `movieId`.
    * **Alasan**: Duplikasi judul dengan genre yang berbeda dapat menyebabkan ambiguitas dalam rekomendasi berbasis konten. Mempertahankan entri dengan genre yang lebih lengkap memastikan representasi film yang lebih akurat.

2.  **Menggabungkan Dataset `movies` dan `ratings`**:
    * **Teknik**: Menggabungkan kedua dataset (`movies_df` dan `ratings_df`) menjadi satu DataFrame (`merged_df`).
    * **Proses**: Menggunakan fungsi `pd.merge()` dengan `movieId` sebagai kunci penggabungan.
    * **Alasan**: Penggabungan ini diperlukan untuk menggabungkan informasi rating pengguna dengan detail film (judul dan genre) agar dapat digunakan dalam pembangunan kedua jenis sistem rekomendasi.

3.  **Memisahkan Genre (One-Hot Encoding) untuk Content-Based Filtering**:
    * **Teknik**: One-Hot Encoding pada kolom `genres`.
    * **Proses**:
        * Kolom `genres` yang berisi string dengan pemisah '|' dipecah menjadi daftar genre.
        * `MultiLabelBinarizer` dari `sklearn.preprocessing` digunakan untuk mengubah daftar genre menjadi representasi biner (0 atau 1) untuk setiap genre unik.
        * DataFrame baru (`genre_matrix`) yang berisi kolom-kolom genre biner digabungkan dengan `merged_df`.
        * Kolom `genres` asli dihapus karena sudah diwakili oleh kolom-kolom one-hot encoded.
    * **Alasan**: Algoritma Content-Based Filtering memerlukan fitur numerik untuk menghitung kemiripan antar item. One-Hot Encoding mengubah genre kategorikal menjadi format yang dapat digunakan untuk perhitungan jarak atau kemiripan, seperti cosine similarity.

4.  **Encoding `userId` dan `movieId` untuk Collaborative Filtering (RecommenderNet)**:
    * **Teknik**: Mengubah `userId` dan `movieId` menjadi kategori numerik terurut.
    * **Proses**: Kolom `userId` dan `movieId` pada `ratings_df` diubah ke tipe data 'category' dan kemudian nilai kode numeriknya diekstrak menggunakan `.cat.codes.values`. Kolom baru `user` dan `movie` dibuat untuk menyimpan nilai-nilai ini.
    * **Alasan**: Model Deep Learning seperti RecommenderNet biasanya memerlukan input berupa integer berurutan untuk embedding layer. Encoding ini memastikan bahwa ID pengguna dan film diubah menjadi format yang sesuai untuk digunakan sebagai input embedding.

5.  **Pembagian Data Latih dan Validasi untuk Collaborative Filtering**:
    * **Teknik**: Pembagian dataset menjadi data latih (training), validasi (validation), dan uji (testing).
    * **Proses**: Data dibagi dengan rasio 60% untuk pelatihan, 20% untuk validasi, dan 20% untuk pengujian menggunakan `train_test_split` dari `sklearn.model_selection`.
    * **Alasan**: Pembagian data ini krusial untuk mengevaluasi performa model secara objektif dan mencegah overfitting. Data latih digunakan untuk melatih model, data validasi untuk fine-tuning hyperparameter selama pelatihan, dan data uji untuk evaluasi akhir model yang tidak terlihat sebelumnya.

## Modeling

### 1. Content-Based Filtering

Pendekatan ini menggunakan informasi genre dari film yang disukai oleh pengguna untuk menemukan film dengan genre serupa. Kemiripan dihitung menggunakan cosine similarity antar representasi one-hot genre film.

**Kelebihan**:
* Tidak memerlukan data dari pengguna lain.
* Cocok untuk cold-start item (film baru).

**Kekurangan**:
* Tidak memperhitungkan pola rating pengguna lain.
* Hanya berdasarkan konten yang tersedia.

**Contoh Rekomendasi (Top-N):**

Sebagai contoh, jika pengguna menyukai "Toy Story (1995)", sistem Content-Based Filtering akan merekomendasikan film-film berikut berdasarkan kemiripan genre:

| movieId | title                                          | genres                                      |
| :------ | :--------------------------------------------- | :------------------------------------------ |
| 2294    | Antz (1998)                                    | Adventure, Animation, Children, Comedy, Fantasy |
| 3114    | Toy Story 2 (1999)                             | Adventure, Animation, Children, Comedy, Fantasy |
| 3754    | Adventures of Rocky and Bullwinkle, The (2000) | Adventure, Animation, Children, Comedy, Fantasy |
| 4016    | Emperor's New Groove, The (2000)               | Adventure, Animation, Children, Comedy, Fantasy |
| 4886    | Monsters, Inc. (2001)                          | Adventure, Animation, Children, Comedy, Fantasy |



Film-film yang direkomendasikan memiliki genre yang identik atau sangat mirip dengan "Toy Story (1995)", yang menunjukkan bahwa pendekatan ini berhasil menemukan film berdasarkan karakteristik konten yang sama.

### 2. RecommenderNet (Deep Learning)

Model RecommenderNet menggunakan dua buah embedding layer (untuk user dan movie) yang dipadukan melalui dot product. Model ini dilatih untuk meminimalkan MSE antara rating prediksi dan rating aktual.

**Kelebihan**:
* Dapat menangkap pola non-linear antara user dan item.
* Performa lebih baik pada skala data besar.

**Kekurangan**:
* Membutuhkan komputasi lebih besar.
* Perlu tuning dan validasi lebih mendalam.

**Contoh Rekomendasi (Top-N):**

Berikut adalah 10 film teratas yang direkomendasikan untuk **User 1** oleh model RecommenderNet:

| movieId | title                                            |
| :------ | :----------------------------------------------- |
| 1066    | Shall We Dance (1937)                            |
| 2202    | Lifeboat (1944)                                  |
| 3201    | Five Easy Pieces (1970)                          |
| 3677    | Baraka (1992)                                    |
| 4789    | Phantom of the Paradise (1974)                   |
| 5747    | Gallipoli (1981)                                 |
| 8207    | Day of the Jackal, The (1973)                    |
| 26810   | Bad Boy Bubby (1993)                             |
| 89759   | Separation, A (Jodaeiye Nader az Simin) (2011)   |
| 177593  | Three Billboards Outside Ebbing, Missouri (2017) |



Rekomendasi ini didasarkan pada prediksi rating tertinggi yang akan diberikan oleh User 1 terhadap film-film yang belum pernah mereka tonton, memanfaatkan pola rating dari pengguna lain yang memiliki preferensi serupa.

## Evaluation

### Metrik Evaluasi

Untuk mengevaluasi performa model rekomendasi ini, kami menggunakan metrik regresi yang umum digunakan dalam skenario prediksi nilai kontinu, serta metrik relevansi untuk Content-Based Filtering:

* **Precision (untuk Content-Based Filtering)**: Untuk Content-Based Filtering, yang tidak melakukan prediksi rating eksplisit, model ini dievaluasi menggunakan *Precision* berdasarkan sejauh mana genre film yang direkomendasikan cocok dengan genre film referensi yang disukai pengguna. Semakin tinggi nilai precision (mendekati 1.0), semakin relevan rekomendasi berdasarkan genre. *Precision* akan mengukur dengan cara membagi antara film yang direkomendasikan oleh sistem dengan film yang sebenarnya direkomendasikan.
* **Root Mean Squared Error (RMSE)**: RMSE mengukur akar rata-rata kuadrat dari selisih antara nilai prediksi dan nilai aktual. Ini adalah metrik yang sensitif terhadap *outlier* (nilai rating yang sangat jauh dari prediksi). Semakin rendah nilai RMSE, semakin baik performa model dalam memprediksi rating secara akurat.
* **Mean Absolute Error (MAE)**: MAE mengukur rata-rata dari selisih absolut antara nilai prediksi dan nilai aktual. MAE memberikan gambaran yang lebih intuitif tentang seberapa besar rata-rata kesalahan prediksi model, dan kurang sensitif terhadap *outlier* dibandingkan RMSE. Semakin rendah nilai MAE, semakin kecil rata-rata kesalahan prediksi model.


Kedua metrik ini relevan untuk proyek sistem rekomendasi yang berfokus pada prediksi rating. RMSE dan MAE memberikan pemahaman yang komprehensif tentang akurasi model dalam memprediksi preferensi pengguna. Precision pada Content-Based Filtering memberikan indikasi kualitas relevansi rekomendasi berdasarkan atribut item.

### Hasil Evaluasi

Proyek ini mengimplementasikan dua skema pemodelan yang berbeda: Content-Based Filtering dan Collaborative Filtering (menggunakan RecommenderNet). Berikut adalah hasil evaluasi untuk masing-masing pendekatan:

* **Content-Based Filtering**:
    * Evaluasi untuk Content-Based Filtering difokuskan pada *genre match* atau kecocokan genre antara film referensi dengan film yang direkomendasikan. Dengan menggunakan film "Toy Story (1995)" sebagai referensi, fungsi evaluasi menunjukkan bahwa:
        * **Precision**: 1.0
    * Nilai precision 1.0 menunjukkan bahwa semua film yang direkomendasikan memiliki genre yang 100% cocok dengan film referensi "Toy Story (1995)". Hal ini mengindikasikan bahwa model Content-Based Filtering bekerja dengan sangat efektif dalam menemukan film-film yang relevan berdasarkan kesamaan genre.

* **Collaborative Filtering (RecommenderNet)**:
    * Model RecommenderNet dilatih untuk memprediksi rating pengguna. Hasil evaluasi pada data uji (test set) menunjukkan:
        * **RMSE**: 1.1749
        * **MAE**: 0.8284
    * Nilai RMSE dan MAE yang relatif rendah menunjukkan bahwa model memiliki presisi yang cukup baik dalam memprediksi rating film. Ini berarti model dapat memprediksi seberapa besar kemungkinan seorang pengguna akan menyukai sebuah film dengan tingkat kesalahan rata-rata sekitar 0.83 rating poin.

**Perbandingan dan Kesimpulan:**

Kedua model memiliki peran yang berbeda dalam sistem rekomendasi:
* Content-Based Filtering unggul dalam merekomendasikan item baru atau untuk pengguna baru yang belum memiliki banyak data rating (masalah *cold-start item*), karena hanya bergantung pada fitur item itu sendiri. Evaluasi *Precision* sebesar 1.0 menunjukkan bahwa model ini sangat baik dalam mengidentifikasi item serupa berdasarkan genre.
* Collaborative Filtering (RecommenderNet) sangat efektif dalam menangkap pola interaksi kompleks antara pengguna dan item, memberikan prediksi rating yang lebih akurat untuk item yang sudah ada dalam interaksi pengguna lain. Dengan RMSE sekitar 1.17 dan MAE sekitar 0.83, model ini memberikan prediksi rating yang cukup andal.

Meskipun Content-Based Filtering tidak dievaluasi dengan metrik regresi, kemampuan kualitatifnya untuk merekomendasikan film berdasarkan kemiripan genre telah terbukti dari hasil contoh dan nilai *Precision*. Di sisi lain, RecommenderNet menunjukkan kinerja yang solid dalam prediksi rating. Kedua model ini saling melengkapi untuk membangun sistem rekomendasi yang komprehensif.

### Keterkaitan dengan Business Understanding

Evaluasi model menunjukkan dampak positif terhadap *Business Understanding* yang telah didefinisikan:

* **Menjawab Problem Statement:**
    * **Bagaimana cara merekomendasikan film kepada pengguna berdasarkan konten film yang telah disukai sebelumnya?** Pendekatan Content-Based Filtering telah berhasil menjawab masalah ini. Dengan menganalisis genre film yang disukai pengguna, sistem mampu menyarankan film lain dengan karakteristik genre yang serupa. Nilai *Precision* 1.0 membuktikan efektivitasnya dalam hal ini. Ini memungkinkan personalisasi rekomendasi berdasarkan profil minat eksplisit pengguna.
    * **Bagaimana memanfaatkan interaksi antar pengguna untuk meningkatkan akurasi rekomendasi?** Model Collaborative Filtering (RecommenderNet) secara efektif memanfaatkan pola rating dari pengguna lain. Nilai RMSE dan MAE yang rendah (masing-masing sekitar 1.17 dan 0.83) menunjukkan bahwa model ini dapat memprediksi rating dengan akurasi yang baik, yang berarti sistem berhasil menggunakan interaksi pengguna untuk memberikan rekomendasi yang lebih relevan dan akurat.

* **Mencapai Goals yang Diharapkan:**
    * **Menghasilkan sistem rekomendasi menggunakan Content-Based Filtering untuk menyarankan film dengan karakteristik serupa.** Goal ini tercapai dengan implementasi Content-Based Filtering yang mampu mengidentifikasi dan merekomendasikan film-film berdasarkan kemiripan genre, sebagaimana dibuktikan oleh *Precision* 1.0.
    * **Mengembangkan sistem rekomendasi menggunakan Collaborative Filtering untuk memanfaatkan pola rating dari pengguna lain.** Goal ini juga tercapai dengan pembangunan model RecommenderNet. Model ini berhasil belajar dari pola rating pengguna dan memprediksi rating yang belum ada, yang merupakan inti dari Collaborative Filtering, dengan tingkat kesalahan yang dapat diterima.

* **Dampak dari Setiap Solusi Statement:**
    * **Menerapkan pendekatan Content-Based Filtering berbasis genre film untuk menemukan film yang mirip.** Solusi ini berdampak langsung pada kemampuan sistem untuk merekomendasikan film bahkan ketika data rating pengguna terbatas atau saat memperkenalkan film baru. Ini meningkatkan kemampuan sistem untuk menangani masalah *cold-start item* dan memberikan rekomendasi yang relevan berdasarkan preferensi konten murni.
    * **Mengimplementasikan Collaborative Filtering berbasis model deep learning RecommenderNet untuk memprediksi rating.** Solusi ini memiliki dampak signifikan pada akurasi prediksi. Dengan memanfaatkan arsitektur *deep learning*, RecommenderNet mampu menangkap hubungan non-linear yang kompleks antara pengguna dan film, menghasilkan prediksi rating yang lebih presisi dibandingkan metode tradisional. Hal ini secara langsung meningkatkan kualitas rekomendasi dan pengalaman pengguna secara keseluruhan, karena saran yang diberikan lebih cenderung sesuai dengan ekspektasi pengguna.

Secara keseluruhan, kedua skema model yang diimplementasikan dalam proyek ini saling melengkapi dan secara kolektif menjawab permasalahan serta mencapai tujuan yang telah ditetapkan dalam *Business Understanding*. Kombinasi pendekatan berbasis konten dan kolaboratif memastikan sistem rekomendasi yang lebih kuat, personal, dan akurat bagi pengguna.