import plotly.graph_objects as go

class VisualizationService:
    @staticmethod
    def build_city_profile_chart(city_data, focus='summary'):
        labels = [
            'Population Density',
            'Housing Units',
            'Migration Rate',
            'Construction Growth Rate'
        ]

        values = [
            city_data.population_density,
            city_data.housing_units,
            city_data.migration_rate,
            city_data.construction_rate
        ]

        fig = go.Figure(data=[
            go.Bar(
                x=labels,
                y=values,
                marker_color=['#2c7be5', '#1eb980', '#f5c518', '#e8590c'],
                text=[f"{city_data.population_density:.0f}", f"{city_data.housing_units}", f"{city_data.migration_rate:.1f}%", f"{city_data.construction_rate:.1f}%"],
                textposition='auto'
            )
        ])

        title = f"{city_data.city_name} Urban Metrics"
        if focus == 'population':
            title = f"{city_data.city_name} Population Density"
        elif focus == 'housing':
            title = f"{city_data.city_name} Housing Units"
        elif focus == 'migration':
            title = f"{city_data.city_name} Migration Rate"
        elif focus == 'construction':
            title = f"{city_data.city_name} Construction Growth Rate"

        fig.update_layout(
            title=title,
            yaxis_title='Value',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=50, b=20)
        )

        return fig.to_dict()

    @staticmethod
    def create_bar_chart(data, title, x_label, y_label):
        fig = go.Figure(data=[
            go.Bar(
                x=list(data.keys()),
                y=list(data.values()),
                marker_color='rgba(56, 189, 248, 0.8)',
                text=[f"{v}" for v in data.values()],
                textposition='auto'
            )
        ])

        fig.update_layout(
            title=title,
            xaxis_title=x_label,
            yaxis_title=y_label,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=50, b=120)
        )

        return fig.to_dict()

    @staticmethod
    def create_pie_chart(data, title):
        fig = go.Figure(data=[
            go.Pie(
                labels=list(data.keys()),
                values=list(data.values()),
                hole=0.3,
                marker_colors=['#2c7be5', '#1eb980', '#f5c518', '#e8590c', '#ff6b6b', '#4ecdc4']
            )
        ])

        fig.update_layout(
            title=title,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=50, b=20)
        )

        return fig.to_dict()
