import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
import requests


# Load and parse the XML file 
def query_Creator(xml_File):
    queries = {}
    tree = ET.parse(xml_File)
    root = tree.getroot()

    for element in root.iter():
        # Handle the start of the element
        #print(element)
        for key, value in element.attrib.items():
            if key=="id":
                id= value

            if "coauthors"==value:
                problemTyp = value
                for child in element:
                    query=f"""
                            PREFIX ns1: <https://zbmath.org/>
                            SELECT DISTINCT ?Author
                            WHERE {{
                            ?document ns1:Author <{child.text}> .
                            ?document ns1:Author ?Author .
                            FILTER (?Author != <{child.text}>) 
                            }}"""
                    #print(query)
                queries[(id,problemTyp)]=query

            if "msc-intersection"==value:
                problemTyp = value
                initclasses = ""
                filterclasses = ""
                for index, child in enumerate(element, start=1):
                    initclasses += f"?Paper ns1:classification ?classification{index} .\n"
                    filterclasses += f"FILTER(CONTAINS(STR(?classification{index}), \"{child.text}\"))\n"
                query = f"""
                            PREFIX ns1: <https://zbmath.org/>

                            SELECT DISTINCT ?Paper
                            WHERE {{
                            {initclasses}                    
                            {filterclasses}
                        }}"""
                #print(query)
                queries[(id,problemTyp)]=query

            if "top-authors" == value:
                problemTyp = value
                for child in element:
                    if 'Keyword'== child.tag:
                        keywordURI= child.text
                    if 'BeforeYear'== child.tag:
                        BeforeYear= child.text
                    if 'AfterYear'== child.tag:
                        AfterYear= child.text
                query = f"""
                            PREFIX ns1: <https://zbmath.org/>
                            SELECT ?Author (COUNT(?document) AS ?count)
                            WHERE {{
                                ?document ns1:Author ?Author ;
                                        ns1:keyword <{keywordURI}> ;
                                        ns1:publicationYear ?year .
                                FILTER (xsd:integer(?year)  > {AfterYear} && xsd:integer(?year)  < {BeforeYear})
                            }}
                            GROUP BY ?Author
                            ORDER BY DESC(?count)
                            LIMIT 10
                            """ 
                #print(query)
                queries[(id,problemTyp)]=query


    
    return queries

def query_big(content: str) -> str:
    # Endpoint for the Blazegraph query
    endpoint = "http://localhost:9999/blazegraph/namespace/kb/sparql"

    # Send a GET request with the query
    result = requests.get(endpoint, params={'query': content})

    # Return the result text
    return result.text


def xml_Creator(queries):
    root = ET.Element("Solutions")

    # Define your SPARQL query
    for key, query in queries.items():
        problem_id , problem_type = key 

        solution = ET.SubElement(root, "Solution", id=str(problem_id))
        #print(query)
        ET.SubElement(solution, "Query").text = query  # Assuming the actual query is not to be stored

   
        # Set the query and execute it
        results = query_big(query)
        dom_tree = minidom.parseString(results)
        tag_elements = dom_tree.getElementsByTagName('binding')
        topAuthor_info = {}
        #print("binding_elements",tag_elements)
        for tag in tag_elements:
            if problem_type == 'coauthors':
                uri = tag.getElementsByTagName('uri')[0].firstChild.nodeValue
                ET.SubElement(solution, "Author").text = uri
                #print("SUBJECT",uri)

            elif problem_type == 'msc-intersection':
                uri = tag.getElementsByTagName('uri')[0].firstChild.nodeValue
                ET.SubElement(solution, "Paper").text = uri
                #print("SUBJECT",uri)

            elif problem_type == 'top-authors':
                if tag.getAttribute('name') == 'Author':
                    uri = tag.getElementsByTagName('uri')[0].firstChild.nodeValue
                    topAuthor_info[uri] = None 
                elif tag.getAttribute('name')=='count':
                    count = tag.getElementsByTagName('literal')[0].firstChild.nodeValue
                    last_author = list(topAuthor_info.keys())[-1] 
                    topAuthor_info[last_author] = count

        if problem_type == 'top-authors':
                    for author_uri, author_count in topAuthor_info.items():
                        if author_count is not None:
                            ET.SubElement(solution, "Author", count=str(author_count)).text = author_uri
             
 
    # Convert the tree to a string
    xml_str = ET.tostring(root, encoding='utf-8').decode('utf-8')

    # format each element in one line
    xml_dom = minidom.parseString(xml_str)
    pretty_xml_as_string = "\n".join([line for line in xml_dom.toprettyxml(indent="").split("\n") if line.strip()])

    # Write the formatted XML to a file
    with open("solutions-mini.xml", "w") as f:
        f.write(pretty_xml_as_string)



queries = query_Creator('problems-mini.xml')
xml_Creator(queries)
 
