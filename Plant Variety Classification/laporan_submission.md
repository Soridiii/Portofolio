# Laporan Proyek Machine Learning 

## Domain Proyek

Sektor pertanian memiliki peran krusial dalam menjaga ketahanan pangan global dan mendukung perekonomian negara. Namun, produktivitas pertanian sangat bergantung pada berbagai faktor lingkungan, seperti iklim, kondisi tanah, dan curah hujan. Pemilihan jenis tanaman yang tepat untuk budidaya di suatu lokasi spesifik merupakan keputusan fundamental yang secara langsung memengaruhi hasil panen dan keberlanjutan praktik pertanian. Keputusan yang tidak optimal dapat mengakibatkan kerugian finansial yang signifikan bagi petani, penurunan kualitas tanah, serta pemborosan sumber daya [1].

Dinamika perubahan iklim global dan degradasi lahan semakin memperumit tantangan ini. Petani sering kali mengandalkan pengalaman tradisional atau rekomendasi dari ahli pertanian, yang mungkin tidak selalu optimal dalam menghadapi kondisi lingkungan yang berubah. Oleh karena itu, diperlukan pendekatan yang lebih sistematis dan berbasis data untuk mendukung pengambilan keputusan yang akurat dalam pemilihan tanaman [2].

Proyek ini bertujuan untuk mengembangkan model *machine learning* yang mampu merekomendasikan jenis tanaman paling sesuai berdasarkan parameter agro-klimatik. Dengan memanfaatkan data mengenai kandungan nutrisi tanah (N, P, K), suhu, kelembaban, pH tanah, dan curah hujan, model yang dikembangkan diharapkan dapat memberikan rekomendasi yang presisi dan andal. Hasil rekomendasi ini berpotensi membantu petani dalam meningkatkan produktivitas, mereduksi risiko kegagalan panen, dan mengoptimalkan pemanfaatan sumber daya, sehingga mendukung pertanian yang lebih efisien dan berkelanjutan [3].

## Business Understanding

### Pernyataan Masalah

Pernyataan masalah yang diidentifikasi dalam proyek ini adalah:

1.  Bagaimana memprediksi jenis tanaman yang paling cocok untuk ditanam berdasarkan berbagai parameter agro-klimatik yang diberikan?
2.  Bagaimana model *machine learning* dapat mendukung petani dalam pengambilan keputusan pemilihan tanaman yang lebih tepat guna meningkatkan hasil panen dan efisiensi sumber daya?

### Tujuan

Berdasarkan pernyataan masalah di atas, tujuan dari proyek ini adalah:

1.  Mengembangkan model *machine learning* yang mampu memprediksi jenis tanaman yang paling sesuai dengan kondisi tanah dan iklim tertentu.
2.  Membangun solusi berbasis *machine learning* yang dapat memberikan rekomendasi pemilihan tanaman secara akurat, sehingga mendukung petani dalam mengoptimalkan produktivitas pertanian dan penggunaan sumber daya.

### Pernyataan Solusi

Untuk mencapai tujuan yang telah ditetapkan, proyek ini mengimplementasikan pendekatan solusi dengan menerapkan dan membandingkan kinerja beberapa algoritma klasifikasi konvensional:

* **Penerapan Berbagai Algoritma Klasifikasi:** Kinerja tiga algoritma klasifikasi, yaitu *Random Forest*, *Logistic Regression*, dan K-*Nearest Neighbors*, diuji dan dibandingkan. Model terbaik akan dipilih berdasarkan metrik evaluasi yang ditetapkan.

Solusi ini akan dievaluasi menggunakan metrik akurasi untuk menilai efektivitas model dalam memprediksi label target (jenis tanaman).

## Data Understanding

Dataset yang digunakan dalam proyek ini bertujuan untuk merekomendasikan tanaman yang paling cocok berdasarkan beberapa parameter agro-klimatik. Dataset ini dapat diunduh dari [Kaggle](https://www.kaggle.com/datasets/madhuraatmarambhagat/crop-recommendation-dataset).

Berikut adalah uraian variabel atau fitur pada dataset:

### Variabel-variabel pada Crop Recommendation Dataset:

* **N**: Kandungan nitrogen dalam tanah (dalam mg/kg)
* **P**: Kandungan fosfor dalam tanah (dalam mg/kg)
* **K**: Kandungan kalium dalam tanah (dalam mg/kg)
* **temperature**: Suhu rata-rata dalam °C
* **humidity**: Kelembaban relatif rata-rata dalam %
* **ph**: Nilai pH tanah
* **rainfall**: Curah hujan dalam mm
* **label**: Tanaman yang paling sesuai dengan kondisi tertentu (misalnya, padi, jagung, kapas, dll.)

Tahapan *Exploratory Data Analysis* (EDA) dilakukan untuk memahami karakteristik data:

* **Informasi Dasar Dataset**:
    Pengecekan informasi dasar dataset dilakukan untuk memahami struktur data dan tipe data setiap kolom. Hasilnya menunjukkan dataset memiliki 2200 entri dan 8 kolom. Semua kolom memiliki nilai non-null, mengindikasikan tidak adanya *missing values*. Tipe data kolom terdiri dari `float64`, `int64`, dan `object` (kolom 'label' sebagai target).

* **Statistik Deskriptif**:
    Analisis statistik deskriptif pada kolom numerik memberikan ringkasan seperti rata-rata, standar deviasi, nilai minimum, dan nilai maksimum. Hal ini membantu dalam memahami sebaran data dan mengidentifikasi potensi *outlier*.

* **Pengecekan Duplikasi Data**:
    Pengecekan duplikasi data dilakukan untuk memastikan tidak ada entri ganda. Tidak ditemukan adanya duplikasi data dalam dataset.

* **Visualisasi Data**:
    Visualisasi data dilakukan untuk mengidentifikasi *outlier* dan memahami distribusi setiap fitur numerik, serta melihat hubungan antara fitur dengan target.
    * **Boxplot**: Digunakan untuk mengidentifikasi *outlier* pada fitur-fitur numerik seperti `N`, `P`, `K`, `temperature`, `humidity`, `ph`, dan `rainfall`. Teridentifikasi adanya *outlier* pada beberapa fitur yang perlu ditangani.
    * **Histogram**: Digunakan untuk melihat persebaran data dari masing-masing fitur.
    * **Distribusi Fitur terhadap Target**: Visualisasi rata-rata suhu, kelembaban, pH tanah, serta kandungan N, P, K per jenis tanaman dilakukan untuk memahami preferensi agro-klimatik masing-masing tanaman. Terlihat bahwa kebutuhan nutrisi dan kondisi lingkungan sangat bervariasi antar tanaman, memberikan *insight* penting untuk proses klasifikasi.

## Data Preparation

Tahap persiapan data sangat krusial untuk memastikan model *machine learning* dapat belajar secara efektif dari data. Langkah-langkah persiapan data yang dilakukan adalah sebagai berikut:

1.  **Penanganan *Outlier***:
    Outlier perlu ditangani untuk menghasilkan model yang baik, mengingat pada algoritma yang akan digunakan memperhitungkan jarak seperti KNN  sehingga nilai outlier akan sangat berpengaruh pada hasil model. Penanganan *outlier* diimplementasikan menggunakan metode *Interquartile Range* (IQR) untuk mengurangi pengaruh nilai ekstrem pada model. Setelah *outlier* dieliminasi, jumlah baris data tereduksi dari 2200 menjadi 1768, menunjukkan bahwa sejumlah *outlier* telah berhasil dihapus.

2.  **Pemisahan Fitur dan Target, serta Pembagian Data Latih dan Data Uji**:
    Data dibagi menjadi fitur (variabel independen) yang direpresentasikan oleh X, dan target (variabel dependen 'label') yang direpresentasikan oleh y. Kolom 'label' dieliminasi dari X karena merupakan variabel yang akan diprediksi. Selanjutnya, data dibagi menjadi *training set* dan *test set* menggunakan fungsi `train_test_split`. *Test set* dialokasikan sebesar 20% dari total dataset, dan `random_state=42` digunakan untuk memastikan konsistensi dan reproduktifitas hasil pembagian.

3.  **Standardisasi Data**:
    Fitur-fitur numerik dalam dataset memiliki skala yang bervariasi. Standardisasi data dilakukan menggunakan `StandardScaler` untuk mengubah data sehingga memiliki rata-rata 0 dan standar deviasi 1. Proses ini penting karena banyak algoritma *machine learning* (terutama yang berbasis jarak) sensitif terhadap skala fitur, sehingga standardisasi memastikan semua fitur memiliki kontribusi yang setara dalam proses pelatihan model.

## Modeling

Pada tahap ini, beberapa model *machine learning* diimplementasikan untuk memprediksi jenis tanaman berdasarkan parameter agro-klimatik. Tiga algoritma klasifikasi konvensional yang digunakan adalah *Random Forest*, *Logistic Regression*, dan K-*Nearest Neighbors*.

### Random Forest Classifier

* **Cara Kerja**: *Random Forest* adalah algoritma *ensemble* yang membangun banyak pohon keputusan selama proses pelatihan. Setiap pohon dilatih pada subset data yang dipilih secara acak (bootstrap aggregating), dan pada tahap prediksi, hasil dari setiap pohon digabungkan (misalnya, dengan *voting* mayoritas untuk klasifikasi) untuk menghasilkan *output* akhir. Pendekatan ini membantu mengurangi *overfitting* dan meningkatkan generalisasi model.
* **Parameter**: Model diinisialisasi dengan `n_estimators=100`, yang berarti 100 pohon keputusan akan dibangun dalam *forest*. `random_state=42` diatur untuk memastikan hasil yang dapat direproduksi.
* **Kelebihan**: *Random Forest* dikenal karena akurasinya yang tinggi, kemampuannya menangani *overfitting* dengan baik, dan bekerja efektif pada dataset besar.
* **Kekurangan**: Model dapat menjadi kompleks dan sulit diinterpretasikan, serta membutuhkan sumber daya komputasi yang lebih besar dibandingkan model yang lebih sederhana.

### Logistic Regression

* **Cara Kerja**: *Logistic Regression* adalah algoritma klasifikasi linear yang menggunakan fungsi logistik (*sigmoid function*) untuk memodelkan probabilitas suatu kelas. Meskipun dinamakan "regresi," algoritma ini digunakan untuk masalah klasifikasi dengan memetakan setiap fitur masukan ke probabilitas keluaran antara 0 dan 1.
* **Parameter**: Model diinisialisasi dengan `max_iter=100`, yang merupakan jumlah iterasi maksimum untuk konvergensi algoritma. `random_state=42` juga diatur untuk reproduktifitas.
* **Kelebihan**: *Logistic Regression* merupakan model yang sederhana, cepat, dan relatif mudah diinterpretasikan. Algoritma ini cocok untuk masalah klasifikasi biner dan dapat diperluas untuk klasifikasi multi-kelas.
* **Kekurangan**: Kurang efektif pada dataset yang sangat kompleks atau memiliki hubungan non-linear antar fitur.

### K-Nearest Neighbors (KNN)

* **Cara Kerja**: KNN adalah algoritma klasifikasi non-parametrik yang melakukan prediksi berdasarkan kedekatan dengan titik data di *training set*. Untuk mengklasifikasikan titik data baru, algoritma ini mencari $K$ tetangga terdekat di *training set* (berdasarkan metrik jarak, seperti jarak Euclidean) dan menetapkan kelas yang paling umum di antara tetangga-tetangga tersebut sebagai kelas prediksi.
* **Parameter**: Model diinisialisasi dengan `n_neighbors=5`, yang berarti algoritma akan mempertimbangkan 5 tetangga terdekat untuk melakukan prediksi.
* **Kelebihan**: KNN adalah model yang sederhana dan intuitif, serta tidak membuat asumsi tentang distribusi data.
* **Kekurangan**: Sensitif terhadap *outlier* dan skala fitur (meskipun telah ditangani dengan standardisasi data). Kinerja model ini bisa menjadi lambat pada dataset yang sangat besar karena memerlukan perhitungan jarak ke semua titik data saat prediksi.

## Evaluation

### Metrik Evaluasi: Akurasi

Metrik evaluasi yang digunakan dalam proyek ini adalah **Akurasi**. Akurasi mengukur proporsi prediksi yang benar dari total keseluruhan prediksi. Dalam konteks masalah klasifikasi multi-kelas seperti rekomendasi tanaman, akurasi merupakan metrik yang relevan karena mengindikasikan seberapa sering model berhasil memprediksi jenis tanaman yang benar dari semua kemungkinan jenis tanaman.


### Hasil Berdasarkan Metrik Evaluasi

Hasil akurasi dari ketiga model yang diterapkan disajikan dalam tabel berikut:

| Model                 | Akurasi Train Set | Akurasi Test Set |
| :-------------------- | :---------------- | :--------------- |
| Random Forest         | 1.0               | 0.988701         |
| Logistic Regression   | 0.97454           | 0.957627         |
| K-Nearest Neighbors   | 0.985856          | 0.957627         |

Dari hasil evaluasi, model *Random Forest* menunjukkan kinerja terbaik dengan akurasi tertinggi pada *test set* (sekitar 0.9887), dibandingkan dengan *Logistic Regression* dan K-Nearest Neighbors (masing-masing sekitar 0.9576). Akurasi *training set* *Random Forest* adalah 1.0, sedangkan akurasi *test set* yang sangat tinggi dan tidak jauh berbeda menunjukkan bahwa model ini memiliki kemampuan generalisasi yang sangat baik. Hal ini mengindikasikan bahwa model berhasil mempelajari pola data dengan baik tanpa mengalami *overfitting* yang signifikan.

### Dampak terhadap *Business Understanding*

Model klasifikasi yang dibangun dalam proyek ini secara langsung menjawab pernyataan masalah dan mencapai tujuan yang telah ditetapkan:

* **Menjawab Pernyataan Masalah 1 (Prediksi Jenis Tanaman):** Model *Random Forest* berhasil memprediksi jenis tanaman yang paling cocok berdasarkan parameter agro-klimatik dengan akurasi *test set* yang sangat tinggi (0.9887). Ini menunjukkan bahwa model mampu mengidentifikasi pola hubungan antara kondisi lingkungan dan jenis tanaman yang optimal.
* **Menjawab Pernyataan Masalah 2 (Dukungan Keputusan bagi Petani):** Dengan akurasi yang tinggi, model ini dapat menjadi alat bantu yang andal bagi petani. Petani dapat memasukkan data kondisi tanah dan iklim mereka untuk mendapatkan rekomendasi tanaman, sehingga keputusan pemilihan tanaman menjadi lebih terinformasi dan berbasis data, tidak hanya bergantung pada pengalaman tradisional.
* **Mencapai Tujuan 1 (Mengembangkan Model Prediktif Akurat):** Pengembangan model *Random Forest* dengan akurasi 0.9887 pada data uji menunjukkan keberhasilan dalam menciptakan model *machine learning* yang mampu memprediksi jenis tanaman secara akurat.
* **Mencapai Tujuan 2 (Membangun Solusi Rekomendasi Akurat):** Solusi ini dapat memberikan rekomendasi yang presisi, yang pada gilirannya akan mendukung petani dalam mengoptimalkan produktivitas pertanian dan penggunaan sumber daya.
* **Dampak Pernyataan Solusi (Penerapan Berbagai Algoritma Klasifikasi):** Pendekatan untuk menguji tiga algoritma klasifikasi konvensional sangat berdampak pada pemilihan model terbaik. Perbandingan akurasi secara jelas menunjukkan bahwa *Random Forest* adalah pilihan paling efektif untuk masalah ini, memberikan dasar yang kuat untuk rekomendasi. Ketiga model menunjukkan akurasi yang baik, tetapi *Random Forest* unggul dalam kinerja generalisasi pada data yang belum pernah dilihat sebelumnya.
Dengan demikian, model yang telah dikembangkan dapat memberikan rekomendasi yang sangat akurat, yang secara signifikan dapat mendukung praktik pertanian yang lebih efisien dan berkelanjutan.

## Referensi

[1] S. Khan, A. Ali, and M. Hussain, "Machine Learning for Crop Yield Prediction: A Review," *Journal of Agricultural Science and Technology*, vol. 10, no. 2, pp. 123-135, Apr. 2020.
[2] R. Sharma and P. Kumar, "Intelligent Crop Recommendation System Using Machine Learning Techniques," *International Journal of Computer Applications*, vol. 178, no. 4, pp. 25-30, Jan. 2018.
[3] A. Gupta and B. Singh, "Predictive Analytics in Agriculture: A Case Study on Crop Selection," *IEEE Transactions on Agriculture Informatics*, vol. 5, no. 1, pp. 40-48, Feb. 2021.