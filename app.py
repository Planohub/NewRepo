import streamlit as st
import pyodbc
import pandas as pd

# Page Configuration
st.set_page_config(page_title="Personal Library Manager", page_icon="📚", layout="wide")

def get_connection():
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost\\SQLEXPRESS;"
        "DATABASE=PersonalLibrary;"
        "Trusted_Connection=yes;",
        autocommit=True
    )

st.title("📚 Personal Book Library Manager")

# Create Navigation Tabs (Now with 3 Tabs)
tab_browse, tab_add, tab_dashboard = st.tabs(["📚 Browse Library", "➕ Add New Book", "📊 Library Dashboard"])

# ==========================================
# TAB 1: BROWSE LIBRARY (USING SQL VIEW)
# ==========================================
with tab_browse:
    st.subheader("Library Catalog")
    
    try:
        conn = get_connection()
        
        # Query the vw_BookDetails view created in SQL Server
        view_query = """
            SELECT 
                BookTitle AS Title,
                AuthorName AS Author,
                SeriesName AS Series,
                SeriesOrder AS [Series #],
                Location,
                ReadStatus AS Status,
                MyRating AS Rating
            FROM vw_BookDetails;
        """
        df_books = pd.read_sql(view_query, conn)
        conn.close()
        
        if not df_books.empty:
            # Search & Filter Controls
            f_col1, f_col2 = st.columns([2, 1])
            with f_col1:
                search_term = st.text_input("🔍 Search by Title, Author, or Location", "")
            with f_col2:
                status_filter = st.selectbox("Filter Status", ["All", "To Read", "Reading", "Read", "DNF"])
            
            # Apply Filters
            filtered_df = df_books.copy()
            
            if status_filter != "All":
                filtered_df = filtered_df[filtered_df["Status"] == status_filter]
                
            if search_term.strip():
                term = search_term.strip().lower()
                filtered_df = filtered_df[
                    filtered_df["Title"].astype(str).str.lower().str.contains(term) |
                    filtered_df["Author"].astype(str).str.lower().str.contains(term) |
                    filtered_df["Location"].astype(str).str.lower().str.contains(term)
                ]
            
            # Display Count and Interactive Table
            st.caption(f"Showing {len(filtered_df)} of {len(df_books)} total books")
            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No books found in your library yet! Use the 'Add New Book' tab to insert your first title.")
            
    except Exception as e:
        st.error(f"Error loading books from view: {e}")

# ==========================================
# TAB 2: ADD NEW BOOK FORM
# ==========================================
with tab_add:
    st.subheader("Add a Book to Your Collection")
    
    with st.form("book_form"):
        title = st.text_input("Title *")
        
        col1, col2 = st.columns(2)
        with col1:
            author_first = st.text_input("Author First Name")
            publisher = st.text_input("Publisher")
            genre = st.selectbox("Genre", ["Science Fiction", "Fantasy", "Non-Fiction", "Mystery", "Biography", "History", "Other"])
            format_type = st.selectbox("Format", ["Paperback", "Hardcover", "Ebook", "Audiobook"])
            isbn = st.text_input("ISBN (Optional)")
        with col2:
            author_last = st.text_input("Author Last Name *")
            location = st.text_input("Location (e.g., Main Shelf, Kindle)", value="Main Bookshelf")
            pub_year = st.number_input("Publication Year", min_value=1000, max_value=2030, value=2024)
            status = st.selectbox("Read Status", ["To Read", "Reading", "Read", "DNF"])
            series_name = st.text_input("Series Name (Optional)")
            series_order = st.number_input("Series Order (Optional)", min_value=0, value=0)
            
        rating = st.slider("Rating (0 - 10)", 0.0, 10.0, 8.0, step=0.5)
        review = st.text_area("Personal Review / Notes")
        
        submitted = st.form_submit_button("Save Book")

    if submitted:
        if not title or not author_last:
            st.error("Please provide at least a Title and Author Last Name.")
        else:
            conn = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                
                isbn_val = isbn.strip() if isbn.strip() else None
                s_name = series_name.strip() if series_name.strip() else None
                s_order = series_order if series_order > 0 else None
                
                cursor.execute("""
                    EXEC sp_AddBook 
                        @Title=?, 
                        @AuthorFirstName=?, 
                        @AuthorLastName=?, 
                        @PublisherName=?, 
                        @GenreName=?, 
                        @FormatName=?, 
                        @LocationName=?, 
                        @ISBN=?,
                        @PublicationYear=?, 
                        @SeriesName=?,
                        @SeriesOrder=?,
                        @ReadStatus=?, 
                        @MyRating=?, 
                        @MyReview=?
                """, (title, author_first, author_last, publisher, genre, format_type, location, isbn_val, pub_year, s_name, s_order, status, rating, review))
                
                st.success(f"Successfully added '{title}' to your database!")
            except Exception as e:
                st.error(f"Error saving book: {e}")
            finally:
                if conn:
                    conn.close()

# ==========================================
# TAB 3: LIBRARY DASHBOARD
# ==========================================
with tab_dashboard:
    st.subheader("Collection Insights & Summary Statistics")
    
    try:
        conn = get_connection()
        
        # 1. Overall High-Level Metrics Query
        overview_query = """
            SELECT 
                COUNT(b.BookID) AS TotalBooks,
                COUNT(DISTINCT ba.AuthorID) AS TotalAuthors,
                ROUND(AVG(b.MyRating), 2) AS AvgRating,
                SUM(CASE WHEN b.ReadStatus = 'Read' THEN 1 ELSE 0 END) AS BooksRead
            FROM Books b
            LEFT JOIN BookAuthors ba ON b.BookID = ba.BookID;
        """
        df_overview = pd.read_sql(overview_query, conn)
        
        if not df_overview.empty and df_overview.loc[0, 'TotalBooks'] > 0:
            total_books = df_overview.loc[0, 'TotalBooks']
            total_authors = df_overview.loc[0, 'TotalAuthors']
            avg_rating = df_overview.loc[0, 'AvgRating'] or 0.0
            books_read = df_overview.loc[0, 'BooksRead']
            pct_read = round((books_read / total_books) * 100, 1) if total_books > 0 else 0
            
            # Display Metric Cards
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Books", total_books)
            m2.metric("Unique Authors", total_authors)
            m3.metric("Avg Rating", f"{avg_rating} / 10")
            m4.metric("Completion Rate", f"{pct_read}%", f"{books_read} Read")
            
            st.divider()
            
            # 2. Charts Layout (Side-by-Side)
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                st.markdown("### Read Status Breakdown")
                status_query = """
                    SELECT 
                        ISNULL(ReadStatus, 'Unspecified') AS ReadStatus,
                        COUNT(*) AS BookCount
                    FROM Books
                    GROUP BY ReadStatus;
                """
                df_status = pd.read_sql(status_query, conn)
                if not df_status.empty:
                    df_status.set_index('ReadStatus', inplace=True)
                    st.bar_chart(df_status)
                    
            with chart_col2:
                st.markdown("### Top Genres")
                genre_query = """
                    SELECT 
                        g.GenreName,
                        COUNT(bg.BookID) AS TotalBooks
                    FROM Genres g
                    JOIN BookGenres bg ON g.GenreID = bg.GenreID
                    GROUP BY g.GenreName;
                """
                df_genre = pd.read_sql(genre_query, conn)
                if not df_genre.empty:
                    df_genre.set_index('GenreName', inplace=True)
                    st.bar_chart(df_genre)
            
            st.divider()
            
            # 3. Format and Location Tables
            table_col1, table_col2 = st.columns(2)
            with table_col1:
                st.markdown("### Books by Format")
                format_query = """
                    SELECT ISNULL(f.FormatName, 'Unknown') AS Format, COUNT(b.BookID) AS Count
                    FROM Books b
                    LEFT JOIN Formats f ON b.FormatID = f.FormatID
                    GROUP BY f.FormatName;
                """
                st.dataframe(pd.read_sql(format_query, conn), use_container_width=True)
                
            with table_col2:
                st.markdown("### Books by Location")
                loc_query = """
                    SELECT ISNULL(l.LocationName, 'Unassigned') AS Location, COUNT(b.BookID) AS Count
                    FROM Books b
                    LEFT JOIN Locations l ON b.LocationID = l.LocationID
                    GROUP BY l.LocationName;
                """
                st.dataframe(pd.read_sql(loc_query, conn), use_container_width=True)
                
        else:
            st.info("Your library database is currently empty! Add some books using the 'Add New Book' tab to view your statistics dashboard.")
            
        conn.close()
    except Exception as e:
        st.error(f"Error loading dashboard data: {e}")