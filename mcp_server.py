from mcp.server.fastmcp import FastMCP
from pydantic import Field
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

#Write a tool to read a doc from the just a doc dictionary

@mcp.tool(
    name="read_doc_contents",
    description="read the contents of a document and return it as a string"
)

def read_document(

    doc_id: str = Field(description="Id of the document to read")
):
    if(doc_id not in docs):
        raise FileNotFoundError(f"Doc with id :-{doc_id} is not found!")
    
    return docs[doc_id]





# TODO: Write a tool to edit a doc

@mcp.tool(
    name="edit_document",
    description="edit the document by replacing the string with a new string in the document's content"
)
def edit_document(
    doc_id: str = Field(description="Id of the document to edit"),
    old_string: str = Field(description="The string in the document to be replaced"),
    new_string: str = Field(description="The new string to replace the old string with")
):
    if(doc_id not in docs):
        raise FileNotFoundError(f"Doc with id :-{doc_id} is not found!")
    
    if(old_string not in docs[doc_id]):
        raise ValueError(f"The string :-{old_string} is not found in the document with id :-{doc_id}!")
    
    docs[doc_id] = docs[doc_id].replace(old_string, new_string)

#  Write a resource to return all doc id's

@mcp.resource("docs://documents", mime_type="application/json")
def list_docs()-> list[str]:
    #We just return the dictionary keys
    return list(docs.keys())
# Write a resource to return the contents of a particular doc
@mcp.resource("docs://documents/{doc_id}",mime_type="text/plain")
def fetch_doc(doc_id: str)->str: 
    if(doc_id not in docs):
        raise FileNotFoundError(f"Doc with id :-{doc_id} is not found!")
    return docs[doc_id]
# Write a prompt to rewrite a doc in markdown format

@mcp.prompt(
    name="format",
    description="formats the document in context using markdown"
)
def format_document(
    doc_id:str = Field(description="Id of the document to be formatted")
)-> list[base.Message]:
    prompt = f"""
Your goal is to reformat a document to be written with markdown syntax.

The id of the document you need to reformat is:
<document_id>
{doc_id}
</document_id>

Add in headers, bullet points, tables, etc as necessary.
Feel free to add in examples where it helps improve clarity.

Use the 'edit_document' tool to edit the document.
After the document has been edited, do not return the document text.
Only return a confirmation that the document was successfully updated.
"""
    return [base.UserMessage(prompt)]
# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
