import streamlit as st
import pandas as pd
import plotly.express as px

# --- KONFIGURACJA STRONY ---
st.set_page_config(page_title="Mój Budżet (Excel)", layout="wide", page_icon="📊")

st.title("📊 Analiza Wydatków (Wersja PANCERNA)")
st.markdown("Wgraj swój plik **.xlsx**. Ten skrypt radzi sobie nawet z błędami formatowania.")

# --- 1. WGARYWANIE PLIKU EXCEL ---
uploaded_file = st.sidebar.file_uploader("Wybierz plik Excel", type=['xlsx', 'xls'])

if uploaded_file is not None:
    try:
        # --- 2. WCZYTYWANIE DANYCH (SILNIK CALAMINE) ---
        # ZMIANA: engine='calamine' naprawia błąd "invalid XML/stylesheet"
        df = pd.read_excel(uploaded_file, skiprows=7, engine='calamine')
        
        # Usuwamy spacje z nazw kolumn
        df.columns = df.columns.astype(str).str.strip()
        
        # Sprawdzamy czy mamy wymagane kolumny
        required_cols = ["Data", "Kwota", "Kategoria", "Nazwa"]
        
        # Czasami calamine wczytuje puste kolumny jako 'Unnamed', więc szukamy elastycznie
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            st.error(f"Błąd! Nie znaleziono kolumn: {missing_cols}.")
            st.write("Dostępne kolumny:", df.columns.tolist())
            st.info("Upewnij się, że wczytujesz zakładkę ze szczegółowymi wydatkami.")
        else:
            # --- 3. CZYSZCZENIE ---
            df = df.dropna(subset=["Data", "Kwota"])
            
            # Konwersja daty
            df["Data"] = pd.to_datetime(df["Data"], errors='coerce')
            
            # Konwersja kwoty (bezpieczna)
            df["Kwota"] = pd.to_numeric(df["Kwota"], errors='coerce')

            # Sortujemy
            df = df.sort_values(by="Data", ascending=False)

            # --- 4. KPI ---
            total_spent = df["Kwota"].sum()
            trans_count = len(df)
            
            col1, col2 = st.columns(2)
            col1.metric("💰 Wydano łącznie", f"{total_spent:,.2f} PLN")
            col2.metric("🧾 Liczba transakcji", trans_count)
            
            st.markdown("---")

            # --- 5. WYKRESY ---
            c1, c2 = st.columns([1, 1])

            with c1:
                st.subheader("🍩 Struktura Wydatków")
                fig_sun = px.sunburst(
                    df, 
                    path=['Kategoria', 'Nazwa'], 
                    values='Kwota',
                    color='Kwota',
                    color_continuous_scale='RdBu_r'
                )
                st.plotly_chart(fig_sun, use_container_width=True)

            with c2:
                st.subheader("📈 Trend w czasie")
                daily = df.groupby("Data")["Kwota"].sum().reset_index()
                fig_bar = px.bar(daily, x="Data", y="Kwota", color="Kwota", template="plotly_dark")
                st.plotly_chart(fig_bar, use_container_width=True)

            # --- 6. TABELA ---
            st.markdown("---")
            st.subheader("🔎 Podgląd danych")
            
            # Filtr
            valid_cats = df["Kategoria"].dropna().astype(str).unique().tolist()
            cat_filter = st.selectbox("Filtruj kategorię:", ["Wszystkie"] + sorted(valid_cats))
            
            if cat_filter != "Wszystkie":
                df_view = df[df["Kategoria"] == cat_filter]
            else:
                df_view = df

            st.dataframe(df_view[["Data", "Kategoria", "Nazwa", "Kwota", "Opis"]], use_container_width=True)

    except Exception as e:
        st.error(f"Wystąpił błąd: {e}")
        st.warning("Jeśli błąd nadal występuje, spróbuj otworzyć plik w Numbers na iPadzie i zapisać go ponownie jako nowy plik Excel.")

else:
    st.info("👈 Wrzuć plik Excel w panelu po lewej.")
