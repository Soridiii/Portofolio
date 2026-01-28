#!/usr/bin/env python
# coding: utf-8

# # Proyek Klasifikasi Gambar: Fruits-360 dataset
# - **Nama:** Muhammad Lutfi Salinggih
# - **Email:** lutfisalinggih@gmail.com
# - **ID Dicoding:** salinggih_

# ## Import Semua Packages/Library yang Digunakan

# In[ ]:


import keras
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report
import tensorflow as tf
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from tensorflow.keras import Model, layers
from tensorflow.keras.preprocessing import image
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.layers import InputLayer, Conv2D, MaxPooling2D, Dense, Flatten, Dropout
from tensorflow.keras.models import Sequential, Model, load_model
from tensorflow.keras.callbacks import ModelCheckpoint, Callback, EarlyStopping, ReduceLROnPlateau


# In[4]:


import os
import shutil
import zipfile
import random
from random import sample
import shutil
from shutil import copyfile
import pathlib
from pathlib import Path
import numpy as np
import pandas as pd
from tqdm.notebook import tqdm as tq


# In[5]:


import cv2
from PIL import Image
import skimage
from skimage import io
from skimage.transform import resize
from skimage.transform import rotate, AffineTransform, warp
from skimage import img_as_ubyte
from skimage.exposure import adjust_gamma
from skimage.util import random_noise


# In[6]:


import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)


# ## Data Preparation

# ### Data Loading

# In[7]:


train_dir = "fruits-360/Training"
test_dir = "fruits-360/Test"


# ### Exploratory

# In[8]:


trainClasses = os.listdir(train_dir)
testClasses = os.listdir(test_dir)
print(len(trainClasses) , trainClasses)
print(len(testClasses) , testClasses)


# In[9]:


cols = 10
rows = (len(trainClasses) // cols) + 1
plt.figure(figsize=(cols * 2, rows * 2.5))
for i , clas in enumerate(trainClasses) :
  imagePath = os.listdir(os.path.join(train_dir,clas))[0]
  fImage = os.path.join(train_dir,clas,imagePath)
  fImage = cv2.imread(fImage)
  fImage = cv2.cvtColor(fImage, cv2.COLOR_BGR2RGB)
  plt.subplot(rows, cols, i + 1)
  plt.imshow(fImage)
  plt.title(clas)
plt.show()


# ## Data Preprocessing

# In[10]:


first_class = os.listdir(train_dir)[0]
first_image_path = os.path.join(train_dir, first_class, os.listdir(os.path.join(train_dir, first_class))[0])

try:
    img = cv2.imread(first_image_path)
    if img is not None:
        height, width, _ = img.shape
        print(f"size: {width}x{height}")
    else:
        print(f"Could not read the image at {first_image_path}")
except Exception as e:
    print(f"An error occurred: {e}")


# In[11]:


listImage = []
labels = []
for folder in os.listdir(train_dir):
    folder_path = os.path.join(train_dir, folder)
    for image_name in os.listdir(folder_path):
        image_path = os.path.join(folder_path, image_name)
        image = cv2.imread(image_path)
        listImage.append(image)
        labels.append(folder)


# In[12]:


print(np.array(listImage).shape,np.array(labels).shape)


# In[13]:


dataset_path = 'fruits-360'

# Augmentasi gambar
train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=10,
    zoom_range=0.1,
    horizontal_flip=True,
    vertical_flip=True,
    brightness_range=(0.9, 1.1)
)

test_datagen = ImageDataGenerator(
    rescale=1./255
)


# ## Splitting

# In[14]:


img_size = (100, 100)
batch_size = 32

# Train generator
train_generator = train_datagen.flow_from_directory(
    directory=f'{dataset_path}/Training',
    target_size=img_size,
    batch_size=batch_size,
    class_mode='categorical',
    subset='training'
)

# Validation generator
val_generator = train_datagen.flow_from_directory(
    directory=f'{dataset_path}/Training',
    target_size=img_size,
    batch_size=batch_size,
    class_mode='categorical',
    subset='validation'
)

# Test generator
test_generator = test_datagen.flow_from_directory(
    directory=f'{dataset_path}/Test',
    target_size=img_size,
    batch_size=batch_size,
    class_mode='categorical'
)


# ## Modelling

# In[15]:


model = Sequential([
    Conv2D(32, (3, 3), activation='relu', input_shape=(100, 100, 3)),
    MaxPooling2D(2, 2),
    Conv2D(32, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    Conv2D(64, (3, 3), activation='relu'),
    MaxPooling2D(2, 2),
    Flatten(),
    Dense(1024, activation='relu'),
    Dropout(0.5),
    Dense(194, activation='softmax')
])

model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy'])
model.summary()


# In[16]:


checkpoint = ModelCheckpoint(
    filepath='best_model.h5',
    monitor='val_accuracy',
    mode='max',
    save_best_only=True,
    verbose=1
)
early_stopping = EarlyStopping(
    monitor='val_loss',
    patience=10,
    restore_best_weights=True,
    verbose=1
)
reduce_lr = ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.2,
    patience=5,
    min_lr=1e-6,
    verbose=1
)

callbacks = [
    checkpoint,
    early_stopping,
    reduce_lr

]


# In[17]:


# Fit model
history = model.fit(
    train_generator,
    validation_data=val_generator,
    steps_per_epoch=1600 // batch_size,
    validation_steps=800 // batch_size,
    epochs=100,
    callbacks=callbacks
)


# ## Evaluasi dan Visualisasi

# In[18]:


acc = history.history['accuracy']
val_acc = history.history['val_accuracy']
loss = history.history['loss']
val_loss = history.history['val_loss']

epochs = range(len(acc))

plt.plot(epochs, acc, 'r')
plt.plot(epochs, val_acc, 'b')
plt.title('Training and Validation Accuracy')
plt.ylabel('accuracy')
plt.xlabel('epoch')
plt.legend(['train', 'val'], loc='upper left')
plt.show()

plt.plot(epochs, loss, 'r')
plt.plot(epochs, val_loss, 'b')
plt.ylabel('loss')
plt.xlabel('epoch')
plt.legend(['train', 'val'], loc='upper left')
plt.title('Training and Validaion Loss')
plt.show()


# In[19]:


model.evaluate(test_generator, verbose=1)


# ## Konversi Model

# ### Konversi TFJS

# In[ ]:


# Convert model.h5 to model
get_ipython().system('tensorflowjs_converter --input_format=keras best_model.h5 tfjs_model')


# ### Konversi TFLite

# In[21]:


export_dir = 'saved_model/'
tf.saved_model.save(model, export_dir)

# Convert SavedModel menjadi vegs.tflite
converter = tf.lite.TFLiteConverter.from_saved_model(export_dir)
tflite_model = converter.convert()

tflite_model_file = pathlib.Path('model.tflite')
tflite_model_file.write_bytes(tflite_model)


# ## Inference (Optional)

# In[26]:


from tensorflow.keras.preprocessing.image import load_img, img_to_array

# Path gambar yang ingin diuji
img_path = train_dir + "/Apple Braeburn 1/0_100.jpg"

# Load dan resize sesuai input model (100x100, RGB)
img = load_img(img_path, target_size=(100, 100))
img_array = img_to_array(img)
img_array = img_array / 255.0  # Normalisasi (sama seperti saat training)
img_array = np.expand_dims(img_array, axis=0)  # Tambah dimensi batch


# In[27]:


predictions = model.predict(img_array)

# Kelas dengan probabilitas tertinggi
predicted_class_index = np.argmax(predictions[0])
confidence = predictions[0][predicted_class_index]

print(
    f"Prediksi kelas: {predicted_class_index} dengan confidence: {confidence:.2f}")

