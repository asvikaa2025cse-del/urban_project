import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

BASE_DIR = Path(__file__).resolve().parents[2]

DATASETS = {
    'district_census': 'india-districts-census-2011.csv',
    'housing_hlpca': 'india_census_housing-hlpca-full.csv',
    'hlpca_columns': 'hlpca-colnames.csv'
}

DATASET_LABELS = {
    'district_census': 'District Census 2011',
    'housing_hlpca': 'Housing HLPCA Full',
    'hlpca_columns': 'HLPCA Column Dictionary'
}

CHART_TYPES = ['bar', 'line', 'scatter']


def _normalize_text(text):
    return re.sub(r'[^a-z0-9]+', ' ', str(text).lower()).strip()


def _best_match(query, choices):
    query_tokens = set(_normalize_text(query).split())
    best_choice = None
    best_score = 0

    for choice in choices:
        choice_tokens = set(_normalize_text(choice).split())
        score = len(query_tokens & choice_tokens)
        if score > best_score:
            best_score = score
            best_choice = choice

    return best_choice if best_score > 0 else None


class CsvService:
    @staticmethod
    def list_datasets():
        return [
            {'key': key, 'label': DATASET_LABELS[key]}
            for key in DATASETS
        ]

    @staticmethod
    def dataset_path(dataset_key):
        if dataset_key not in DATASETS:
            raise ValueError(f"Dataset '{dataset_key}' not available")
        return BASE_DIR / DATASETS[dataset_key]

    @staticmethod
    def _apply_filters(df, filters):
        if not filters:
            return df

        operators = {
            'equals': lambda series, value: series.astype(str).str.lower() == str(value).lower(),
            'contains': lambda series, value: series.astype(str).str.contains(str(value), case=False, na=False),
            'gt': lambda series, value: pd.to_numeric(series, errors='coerce') > float(value),
            'gte': lambda series, value: pd.to_numeric(series, errors='coerce') >= float(value),
            'lt': lambda series, value: pd.to_numeric(series, errors='coerce') < float(value),
            'lte': lambda series, value: pd.to_numeric(series, errors='coerce') <= float(value),
        }

        for filter_rule in filters:
            field = filter_rule.get('field')
            operator = filter_rule.get('operator')
            value = filter_rule.get('value')
            if field not in df.columns or operator not in operators or value is None or str(value).strip() == '':
                continue
            try:
                df = df[operators[operator](df[field], value)]
            except Exception:
                continue

        return df

    @staticmethod
    def get_dataset_fields(dataset_key):
        df = CsvService.load_dataset(dataset_key, nrows=100)
        return {
            'dataset': dataset_key,
            'label': DATASET_LABELS.get(dataset_key, dataset_key),
            'columns': df.columns.tolist(),
            'numeric_columns': df.select_dtypes(include='number').columns.tolist(),
            'string_columns': df.select_dtypes(include='object').columns.tolist(),
            'preview_rows': df.head(10).fillna('').to_dict(orient='records')
        }

    @staticmethod
    def load_dataset(dataset_key, nrows=None, usecols=None, filters=None):
        path = CsvService.dataset_path(dataset_key)
        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found: {path}")

        df = pd.read_csv(path, usecols=usecols, nrows=nrows, low_memory=False)
        if filters:
            df = CsvService._apply_filters(df, filters)
        return df

    @staticmethod
    def summarize_dataset(dataset_key):
        path = CsvService.dataset_path(dataset_key)
        df = CsvService.load_dataset(dataset_key, nrows=500)
        numeric_cols = df.select_dtypes(include='number').columns.tolist()
        sample_rows = df.head(5).fillna('').to_dict(orient='records')

        row_count = 0
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                row_count = sum(1 for _ in f) - 1
        except OSError:
            row_count = int(df.shape[0])

        return {
            'dataset': dataset_key,
            'label': DATASET_LABELS.get(dataset_key, dataset_key),
            'rows': row_count,
            'columns': df.columns.tolist(),
            'numeric_columns': numeric_cols,
            'sample_rows': sample_rows,
            'preview': sample_rows
        }

    @staticmethod
    def generate_chart(dataset_key, x_field=None, y_field=None, chart_type='bar', max_rows=2000, filters=None):
        df = CsvService.load_dataset(dataset_key, nrows=None, filters=filters)
        df = df.dropna(how='all')

        if df.empty:
            raise ValueError('No data available to visualize after applying filters')

        if x_field is None:
            string_cols = df.select_dtypes(include='object').columns.tolist()
            x_field = string_cols[0] if string_cols else df.columns[0]

        if x_field not in df.columns:
            raise ValueError(f"X axis field '{x_field}' not found in dataset {dataset_key}")

        if y_field and y_field not in df.columns:
            raise ValueError(f"Y axis field '{y_field}' not found in dataset {dataset_key}")

        numeric_cols = df.select_dtypes(include='number').columns.tolist()
        if y_field is None:
            y_field = numeric_cols[0] if numeric_cols else None

        if chart_type == 'histogram' and y_field is None:
            raise ValueError('Histogram requires a numeric Y field to plot')

        if chart_type == 'pie':
            if y_field is None or not pd.api.types.is_numeric_dtype(df[y_field]):
                chart_df = df.groupby(x_field, as_index=False).size().rename(columns={'size': 'count'})
                y_field = 'count'
            else:
                chart_df = df.groupby(x_field, as_index=False)[y_field].sum()
        elif chart_type == 'histogram':
            series = pd.to_numeric(df[y_field], errors='coerce').dropna()
            fig = go.Figure(data=[go.Histogram(x=series, nbinsx=30, marker_color='rgba(56, 189, 248, 0.8)')])
            fig.update_layout(
                title=f"{DATASET_LABELS.get(dataset_key, dataset_key)}: {y_field} distribution",
                xaxis_title=y_field,
                yaxis_title='Frequency',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=20, r=20, t=50, b=120)
            )
            return {
                'dataset': dataset_key,
                'x_field': x_field,
                'y_field': y_field,
                'chart_type': chart_type,
                'chart_data': fig.to_dict(),
                'preview_rows': df.head(20).fillna('').to_dict(orient='records')
            }
        else:
            chart_df = df[[x_field, y_field]].dropna()
            if not pd.api.types.is_numeric_dtype(chart_df[y_field]):
                chart_df = chart_df.groupby(x_field, as_index=False)[y_field].count()
                y_field = 'count'
            else:
                chart_df = chart_df.groupby(x_field, as_index=False)[y_field].mean()

        chart_df = chart_df.sort_values(by=y_field, ascending=False)
        if max_rows and len(chart_df) > max_rows:
            chart_df = chart_df.head(max_rows)

        x_values = chart_df[x_field].astype(str).tolist()
        y_values = chart_df[y_field].astype(float).tolist()

        fig = go.Figure()
        if chart_type == 'line':
            fig.add_trace(go.Scatter(x=x_values, y=y_values, mode='lines+markers', name=y_field))
        elif chart_type == 'scatter':
            fig.add_trace(go.Scatter(x=x_values, y=y_values, mode='markers', marker=dict(size=8), name=y_field))
        elif chart_type == 'pie':
            fig.add_trace(go.Pie(labels=x_values, values=y_values, hole=0.35, marker_colors=['#2c7be5', '#1eb980', '#f5c518', '#e8590c', '#ff6b6b', '#4ecdc4']))
        else:
            fig.add_trace(go.Bar(x=x_values, y=y_values, marker_color='rgba(56, 189, 248, 0.8)', name=y_field))

        fig.update_layout(
            title=f"{DATASET_LABELS.get(dataset_key, dataset_key)}: {y_field} by {x_field}",
            xaxis_title=x_field,
            yaxis_title=y_field,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=50, b=120)
        )

        return {
            'dataset': dataset_key,
            'x_field': x_field,
            'y_field': y_field,
            'chart_type': chart_type,
            'chart_data': fig.to_dict(),
            'preview_rows': df.head(20).fillna('').to_dict(orient='records')
        }

    @staticmethod
    def infer_visualization(query):
        query_lower = query.lower()
        dataset_key = None

        if 'housing' in query_lower or 'hlpca' in query_lower:
            dataset_key = 'housing_hlpca'
        elif 'district' in query_lower or 'census' in query_lower:
            dataset_key = 'district_census'
        else:
            dataset_key = 'housing_hlpca'

        df = CsvService.load_dataset(dataset_key, nrows=500)
        chart_type = 'bar'
        if 'line' in query_lower or 'trend' in query_lower:
            chart_type = 'line'
        elif 'scatter' in query_lower or 'relationship' in query_lower:
            chart_type = 'scatter'

        x_field = CsvService._find_field_in_query(query_lower, df.columns.tolist(), prefer_string=True)
        y_field = CsvService._find_field_in_query(query_lower, df.columns.tolist(), prefer_string=False)

        if x_field is None or y_field is None or x_field == y_field:
            string_cols = df.select_dtypes(include='object').columns.tolist()
            numeric_cols = df.select_dtypes(include='number').columns.tolist()
            x_field = x_field or (string_cols[0] if string_cols else df.columns[0])
            y_field = y_field or (numeric_cols[0] if numeric_cols else None)

        if y_field is None:
            return {
                'dataset': dataset_key,
                'chart_data': None,
                'message': 'Unable to infer a chart field from the query. Please specify x and y fields.'
            }

        return CsvService.generate_chart(dataset_key, x_field=x_field, y_field=y_field, chart_type=chart_type)

    @staticmethod
    def _find_field_in_query(query, columns, prefer_string=True):
        return _best_match(query, columns)
