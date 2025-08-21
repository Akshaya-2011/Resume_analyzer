import fitz

def main():
    print("PyMuPDF (fitz) version info:")
    print(fitz.__doc__)

    # Test if fitz.open() works
    try:
        doc = fitz.open()  # open empty document
        print("fitz.open() works correctly!")
        doc.close()
    except AttributeError:
        print("Error: fitz.open() is not available.")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
import fitz
print(fitz.__file__)
