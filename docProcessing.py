
import io
import os
from markitdown import MarkItDown
from langchain.text_splitter import RecursiveCharacterTextSplitter


## Functions to extract text from PDF and images
md = MarkItDown()
text_splitter = RecursiveCharacterTextSplitter(chunk_size=525, chunk_overlap=100)

class pdfDoc:
    def __init__(self):
        self.textId = []
        self.pageText = []
        self.docId = []
        self.docSource = []

def process_file(pdf_path, doc_number, doc_name):

    columns = ['topic_name', 'subtopic_name', 'chunk_num', 'data_visibility','txt']
    
    doc = pdfDoc()
        
    for fName in fileNames:
        print(fName)
        result = md.convert(fName)
        
        chunks = text_splitter.split_text(result.text_content)
        for i in range(len(chunks)):
            doc.docId.append(doc_number)
            doc.docSource.append(doc_name)
            doc.textId.append(i)
            doc.pageText.append(chunks[i])


def extract_text_from_image(image):
    '''Function to extract text from a PIL image'''
    text = pytesseract.image_to_string(image)
    return text

def extract_text_from_pdf(pdf_path, doc_number, doc_name, splitText = True):
    # Open the PDF file
    sourceDoc = fitz.open(pdf_path)
    
    # Initialize variables to store extracted text
    text = "" 
    doc = pdfDoc()
    
    # split the doc into smaller chunks i.e. chunk_size=500
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=525, chunk_overlap=100)
    
    # Iterate over all the pages in the document to get the images
    for i in range(sourceDoc.page_count):
        # Get the current page
        page = sourceDoc[i]
            
        # Render the page to an image
        pix = page.get_pixmap()
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        
        # Extract text directly from the page image
        image_text = extract_text_from_image(img)
        text += image_text

    chunks = []
    if splitText:
        chunks = splitText(text)
    else:
        chunks.append(text)
    
    for n in range(len(chunks) - 1):
        doc.docId.append(doc_number)
        doc.docSource.append(doc_name)
        doc.textId.append(n)
        doc.pageText.append(chunks[n])
    
    return doc

def extract_markdown_from_pdf(pdf_path, doc_number, doc_name):
    global debug
    # Initialize variables to store extracted text
    text = "" 
    doc = pdfDoc()
    maxSize = 1500

    text = pymupdf4llm.to_markdown(pdf_path).replace('\ufffd', '')
        
    if len(text) == 0:
        if debug:
            print("no text found for document, attempt OCR")
        text = extract_text_from_pdf(pdf_path, doc_number, doc_name, False).pageText[0]


    # split the text into manageable parts for NLP processing
    #  For openAI, do not split the PDF file
    chunks = []
    chunks = splitText(text)    

    for n in range(len(chunks)):        
        doc.docId.append(doc_number)
        doc.docSource.append(doc_name)
        doc.textId.append(n)
        doc.pageText.append(chunks[n])

    return doc

def extract_text_from_xls(xls_path, doc_number, doc_name):

    doc = pdfDoc()

    xls = pd.ExcelFile(xls_path)
    sheets = xls.sheet_names
    for n in range(len(sheets) - 1):
        df = pd.read_excel(io = xls, sheet_name = sheets[n], header = None, dtype=str)
        df = df.apply(lambda x: x.str.replace('\n', '<br>') if x.dtype == 'object' else x)
        df = df.fillna('')
        doc.docId.append(doc_number)
        doc.docSource.append(doc_name)
        doc.textId.append(n)
        doc.pageText.append(sheets[n] + '\n' + df.to_markdown() + '\n')
    return doc

def splitText(text):
    maxSize = 800
    chunks = []
    text_splitter = RecursiveCharacterTextSplitter(chunk_size = maxSize, chunk_overlap = 75)
    try:
        chunks = text_splitter.split_text(text)
    except Exception as e:
        # try manual chunking
        chunks = manual_splitter(text, maxSize)
    
    return chunks

def manual_splitter(text, maxSize):
    start = 0
    chunks = []
    
    try:
        while True:
            size = maxSize if len(text) > (start + maxSize) else (len(text) - start)
            chunks.append(text[start : size])
            start += size
            if start == len(text):
                break
    except:
        # I give up...just return the whole text
        chunks.append(text)

    return chunks
    
def crawlFiles(user_path, recurse=True):
    fileList = []
    pdf_paths = os.scandir(user_path)

    for fileName in pdf_paths:
        # print(fileName.is_dir())
        if fileName.is_dir():
            if recurse:
                fileList = fileList + crawlFiles(fileName.path, recurse=True)
        else:
            fileList.append(fileName.path)

    return fileList

