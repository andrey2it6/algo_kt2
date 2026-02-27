import networkx as nx
import matplotlib.pyplot as plt
from typing import Optional, List
from arc.dependency_graph import DependencyGraph


class DependencyVisualizer:
    """
    Класс для визуализации графа зависимостей
    """
    
    def __init__(self, graph: DependencyGraph):
        """
        Args:
            graph: граф зависимостей
        """
        self.graph = graph
        self.nx_graph = self._build_networkx_graph()
    
    def _build_networkx_graph(self) -> nx.DiGraph:
        """
        Построить NetworkX граф из DependencyGraph
        
        Returns:
            Ориентированный граф NetworkX
        """
        G = nx.DiGraph()
        
        # добавляем все компоненты
        for component in self.graph.components:
            G.add_node(component)
        
        # добавляем ребра
        for component in self.graph.components:
            dependencies = self.graph.get_direct_dependencies(component)
            for dep in dependencies:
                G.add_edge(component, dep)
        
        return G
    
    def visualize(self, 
                  filename: Optional[str] = None,
                  highlight_components: Optional[List[str]] = None,
                  show_cycles: bool = True,
                  figsize: tuple = (12, 8)) -> None:
        """
        Визуализировать граф зависимостей
        
        Args:
            filename: имя файла для сохранения (если None - только показать)
            highlight_components: компоненты для подсветки
            show_cycles: показывать циклы красным
            figsize: размер фигуры
        """
        plt.figure(figsize=figsize)
        
        # используем hierarchical layout для лучшего отображения
        try:
            pos = nx.spring_layout(self.nx_graph, k=2, iterations=50)
        except:
            pos = nx.shell_layout(self.nx_graph)
        
        # цвета для узлов
        node_colors = []
        for node in self.nx_graph.nodes():
            if highlight_components and node in highlight_components:
                node_colors.append('#FFD700')  # золотой для подсветки
            else:
                node_colors.append('#87CEEB')  # голубой по умолчанию
        
        # рисуем узлы
        nx.draw_networkx_nodes(self.nx_graph, pos, 
                              node_color=node_colors,
                              node_size=2000,
                              alpha=0.9)
        
        # рисуем ребра
        nx.draw_networkx_edges(self.nx_graph, pos,
                              edge_color='gray',
                              arrows=True,
                              arrowsize=20,
                              arrowstyle='->',
                              width=2,
                              alpha=0.6)
        
        # подсвечиваем циклы если нужно
        if show_cycles:
            try:
                cycles = list(nx.simple_cycles(self.nx_graph))
                if cycles:
                    # рисуем циклы красным
                    for cycle in cycles:
                        cycle_edges = [(cycle[i], cycle[(i+1) % len(cycle)]) 
                                      for i in range(len(cycle))]
                        nx.draw_networkx_edges(self.nx_graph, pos,
                                             edgelist=cycle_edges,
                                             edge_color='red',
                                             width=3,
                                             alpha=0.8,
                                             arrows=True,
                                             arrowsize=20)
            except:
                pass
        
        # рисуем подписи
        nx.draw_networkx_labels(self.nx_graph, pos,
                               font_size=10,
                               font_weight='bold',
                               font_color='black')
        
        # заголовок
        is_acyclic = self.graph.is_acyclic()
        status = "Ациклический ✓" if is_acyclic else "Есть циклы ✗"
        plt.title(f"Граф зависимостей ({status})", 
                 fontsize=16, fontweight='bold')
        
        plt.axis('off')
        plt.tight_layout()
        
        # сохраняем или показываем
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Граф сохранен в: {filename}")
        
        plt.show()
    
    def get_graph_stats(self) -> dict:
        """
        Получить статистику графа
        
        Returns:
            Словарь со статистикой
        """
        stats = {
            'количество_компонентов': self.nx_graph.number_of_nodes(),
            'количество_зависимостей': self.nx_graph.number_of_edges(),
            'ациклический': self.graph.is_acyclic(),
        }
        
        # проверяем циклы
        try:
            cycles = list(nx.simple_cycles(self.nx_graph))
            stats['количество_циклов'] = len(cycles)
            if cycles:
                stats['циклы'] = cycles
        except:
            stats['количество_циклов'] = 0
        
        # компоненты без зависимостей
        no_deps = [n for n in self.nx_graph.nodes() if self.nx_graph.out_degree(n) == 0]
        stats['компоненты_без_зависимостей'] = no_deps
        
        return stats
    
    def export_to_dot(self, filename: str) -> None:
        """
        Экспортировать граф в формат DOT (Graphviz)
        
        Args:
            filename: имя файла для сохранения
        """
        try:
            from networkx.drawing.nx_agraph import write_dot
            write_dot(self.nx_graph, filename)
            print(f"DOT файл сохранен: {filename}")
        except ImportError:
            # альтернативный способ
            nx.nx_pydot.write_dot(self.nx_graph, filename)
            print(f"DOT файл сохранен: {filename}")
