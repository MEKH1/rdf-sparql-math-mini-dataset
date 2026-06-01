import xml.sax
import io
from rdflib import Graph, URIRef, Literal, Namespace
from urllib.parse import quote

class XmlContentHandler(xml.sax.ContentHandler):
   def __init__(self):
      self.currentElement = ''
      self.currentData = ''  
      self.document = None
      self.records = []

   def startElement(self, tag, attrs):
      self.currentElement = tag
      if tag == 'record':
         self.document = {'document_id': '', 'author_id': [], 'classification': [], 'keyword': [], 'publication_year': ''}
      elif tag in ['zbmath:document_id','zbmath:author_ids', 'zbmath:classifications', 'zbmath:keywords', 'zbmath:publication_year']:
         self.currentData = ''

   def endElement(self, tag):
      if tag == 'record':
         self.records.append(self.document)
         self.document = None
      elif self.document is not None:
         if tag == 'zbmath:document_id':
            self.document['document_id'] = self.currentData

         elif tag == 'zbmath:author_ids':
            authors = self.currentData.split('\n')
            authors = [author.strip() for author in authors if author.strip()]
            self.document['author_id'].extend(authors)
         elif tag == 'zbmath:classifications':
            classifications = self.currentData.split('\n')
            classifications = [classification.strip() for classification in classifications if classification.strip()]
            self.document['classification'].extend(classifications)
         elif tag == 'zbmath:keywords':
            keywords = self.currentData.split('\n')
            keywords = [keyword.strip() for keyword in keywords if keyword.strip()]
            self.document['keyword'].extend(keywords)

            
         elif tag == 'zbmath:publication_year':
            self.document['publication_year'] = self.currentData

   def characters(self, content):
      if self.currentElement in ['zbmath:document_id', 'zbmath:author_id', 'zbmath:classification', 'zbmath:keyword', 'zbmath:publication_year']:
         self.currentData += content

def preprocess_xml_file(file_path):
   with open(file_path, 'r', encoding='utf-8') as file:
      lines = file.readlines()
   cleaned_content = ''.join(lines[1:])
   return io.StringIO(cleaned_content)

def parse_xml_file(file_path):
   cleaned_xml = preprocess_xml_file(file_path)
   handler = XmlContentHandler()
   xml.sax.parse(cleaned_xml, handler)
   return handler.records

parsed_data = parse_xml_file('mini-dataset.xml')
print(parsed_data)



# Create a Graph
g = Graph()

# Define Namespaces
ZBMATH = Namespace("https://zbmath.org/")

for record in parsed_data:
    # Create a unique URI for each document
    # Add triples for each attribute
    # Using ZBMATH namespace as an example
    
   doc_uri = URIRef(f"https://zbmath.org/?q=an%3A{record['document_id']}")
   if record['document_id']:
      document_uri =URIRef(f"https://zbmath.org/?q=an%3A{record['document_id']}")
      g.add((doc_uri, ZBMATH.documentID, document_uri))

   for author_id in record['author_id']:
      author_uri =URIRef(f"https://zbmath.org/authors/?q=ai%3A{author_id}")
      g.add((doc_uri, ZBMATH.Author, author_uri ))

   for classification in record['classification']:
      classification_uri =URIRef(f"https://zbmath.org/classification/?q=cc%3A{classification}")
      g.add((doc_uri, ZBMATH.classification, classification_uri))

    
   for keyword in record['keyword']:
      keyword = keyword.replace(' ', '+')
      keyword = quote(keyword, safe=":/?=&/-( =;,)+'.")
      keyword_uri =URIRef(f"https://zbmath.org/?q=ut%3A{keyword}")

      g.add((doc_uri, ZBMATH.keyword, keyword_uri))
  
   if record['publication_year']:
      g.add((doc_uri, ZBMATH.publicationYear, Literal(record['publication_year'])))
      
# Serialize the graph in Turtle format
print(g.serialize("output_mini_data_set.rdf", format="application/rdf+xml"))



