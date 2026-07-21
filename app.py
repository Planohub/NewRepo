import streamlit as st
import pyodbc

# Database Connection
def get_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost\\SQLEXPRESS;"
        "DATABASE=PersonalLibrary;"
        "Trusted_Connection=yes;"
    )

st.title("📚 Add New Book to Library")

# Form Fields
with st.form("book_form"):
    title = st.text_input("Title *")
    
    col1, col2 = st.columns(2)
    with col1:
        author_first = st.text_input("Author First Name")
        publisher = st.text_input("Publisher")
        genre = st.selectbox("Genre", ["Science Fiction", "Fantasy", "Non-Fiction", "Mystery", "Biography", "Other"])
        format_type = st.selectbox("Format", ["Paperback", "Hardcover", "Ebook", "Audiobook"])
    with col2:
        author_last = st.text_input("Author Last Name *")
        location = st.text_input("Location (e.g., Main Shelf, Kindle)", value="Main Bookshelf")
        pub_year = st.number_input("Publication Year", min_value=1000, max_value=2030, value=2024)
        status = st.selectbox("Read Status", ["To Read", "Reading", "Read", "DNF"])
        
    rating = st.slider("Rating (0 - 10)", 0.0, 10.0, 8.0, step=0.5)
    review = st.text_area("Personal Review / Notes")
    
    submitted = st.form_submit_button("Add Book")

# Handle Form Submission
if submitted:
    if not title or not author_last:
        st.error("Please provide at least a Title and Author Last Name.")
    else:
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Execute Stored Procedure
            cursor.execute("""
                EXEC sp_AddBook 
                    @Title=?, 
                    @AuthorFirstName=?, 
                    @AuthorLastName=?, 
                    @PublisherName=?, 
                    @GenreName=?, 
                    @FormatName=?, 
                    @LocationName=?, 
                    @PublicationYear=?, 
                    @ReadStatus=?, 
                    @MyRating=?, 
                    @MyReview=?
            """, (title, author_first, author_last, publisher, genre, format_type, location, pub_year, status, rating, review))
            
            conn.commit()
            conn.close()
            st.success(f"Successfully added '{title}' to your database!")
        except Exception as e:
            st.error(f"Error saving book: {e}")