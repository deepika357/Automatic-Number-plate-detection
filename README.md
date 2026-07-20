# Automatic-Number-plate-detection-for-Indian-vehicles
5th semester EC351 (Introduction to Algorithms)  project: ANPR on Indian vehicles

## Automatic number plate recognition (ANPR):
Number Plate recognition, also called License Plate realization or recognition using image processing methods is a potential research area in smart cities and the Internet of Things. An exponential increase in the number of vehicles necessitates the use of automated systems to maintain vehicle information for various purposes.

![ANPR](ANPR.jpg)

## Implementation: 
In the proposed algorithm an efficient method for recognition of Indian vehicle number plates has been devised. We are able to deal with noisy, low illuminated, cross angled, non-standard font number plates. This work employs several image processing techniques such as, morphological transformation, Gaussian smoothing, Gaussian thresholding and Sobel edge detection method in the pre-processing stage, afterwhich number plate segmentation, contours are applied by border following and contours are filtered based on character dimensions and spatial localization. Finally we apply Optical Character Recognition (OCR) to recognize the extracted characters. The detected texts are stored in the database, further which they are sorted and made available for searching. 

This project will work efficiently in recognizing owner's vehicle in small Institutions/Housing societies/Apartments. We can further modify the code to use it in other areas where ANPR is necessary. 

![Output](Result.png)

Refer [Project_Report.pdf](Project_Report.pdf) and [Project Implementation vedio](https://drive.google.com/file/d/1ftCxlbQqHYLonTMoqEFcAyVe4OKleW2j/view?usp=sharing)  for more details regarding the implementation. 

Give the path of folders "Dataset" and "Search_image" while executing [Program.py](Program.py)

## Getting Started

### Install Python dependencies

Run the following command from the project root:

```powershell
python -m pip install -r requirements.txt
```

### Install Tesseract OCR

This project uses `pytesseract` and requires the Tesseract engine installed on your system. On Windows, install Tesseract and ensure `tesseract.exe` is available at:

```
C:\Program Files\Tesseract-OCR\tesseract.exe
```

If Tesseract is installed elsewhere, update the path in `Program.py`:

```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Path\To\tesseract.exe'
```

### Run the web app

Start the Flask application:

```powershell
python app.py
```

Open the browser at `http://127.0.0.1:5000` to use the toll gate payment interface.

### Run the number plate detector

Run the ANPR detection script:

```powershell
python Program.py
```

This script reads images from `Dataset/` and `Search_Image/`, detects plates, and checks registered vehicles against the local SQLite database.

## Notes

- The web app stores payment records in `vehicles.db`.
- The QR code image is generated as `static/qrcode.png`.
- The Arduino gate control in `Program.py` is optional and can be disabled if no Arduino is connected.

## References:
* M M Shidore, and S P Narote. (2011) “Number Plate Recognition for Indian Vehicles” International Journal of Computer Science and  Network Security 11 (2): 143-146 
* Sang Kyoon Kim, D. W. Kim and Hang Joon Kim. (1996) “A recognition of vehicle license plate using a genetic algorithm based segmentation,” Proceedings of 3rd IEEE International Conference on Image Processing, Lausanne. 
* https://docs.opencv.org/master/
* https://github.com/anuj-badhwar/Indian-Number-Plate-Recognition-System

