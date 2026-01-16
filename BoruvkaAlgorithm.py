import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

class Graph():
    """
    Tracks the nodes and the relationship between nodes (edges) in an undirected graph. 

    Attributes:
        graphAdjMat: The adjacency matrix used to create the graph
        graphNodes: A dictionary containing all node IDs and their associated node object instance
        graphEdges: A dictionary containing all edge IDs and their associated edge object instance
    """

    class Node():
        """
        Defines an instance of a node in a graph. 

        Attributes:
            title: The Node ID
            adjacentNodes: Dictionary of nodes titles that are adjacent to the node, and the associated edge weight
        """

        def __init__(self, nodeID, adjacentNodes):
            """Initialises a node instance"""
            self.nodeID = nodeID
            self.adjacentNodes = adjacentNodes

        def addAdjacentNode(self, nextNode, weight):
            """
            Adds an entry to the adjacentNodes dictionary

            Parameters:
                nextNode: The node object instance of an adjacent node
                weight: The weight of the edge between this node and the adjacent node
            """
            nodeID = nextNode.getNodeID()
            self.adjacentNodes[nodeID] = weight
        
        def getNodeID(self):
            """Returns the node ID of the node"""
            return self.nodeID

        def getAdjacentNodes(self):
            """Returns the adjacentNodes dictionary"""
            return self.adjacentNodes
        
    class Edge():
        """A representation of the relationship between two nodes (if it exists)
        
        Attributes:
            edgeID: A string in the format "NodeID1_NodeID2" used to identify the edge
            nodeA: The smalllest node object in the edge
            nodeB: The biggest node object of the in the egde
            weight: The weight of the edge
            used: Tracks whether an edge has already been used (when forming an MST)
        """
        def __init__(self, edgeID, node1, node2, weight):
            """Initialses an edge instance"""
            self.weight = weight
            self.edgeID = edgeID
            self.used = False

            if node1.getNodeID() < node2.getNodeID():
                self.nodeA = node1
                self.nodeB = node2
            else:
                self.nodeA = node2
                self.nodeB = node1

        def getFirstNode(self):
            """Returns the object of the first node in the edge"""
            return self.nodeA
    
        def getSecondNode(self):
            """Returns the object of the second node in the edge"""
            return self.nodeB
        
        def getEdgeID(self):
            """Returns the ID associated with the edge"""
            return self.edgeID
        
        def getWeight(self):
            """Returns the weight of the edge"""
            return self.weight
        
        def setAsUsed(self):
            """Marks the node as already being used"""
            self.used = True

        def getUsedState(self):
            """Returns true if the node has been used"""
            return self.used
    
    def __init__(self, adjacencyMatrix):
        """Initialises graph instance"""
        self.graphAdjMat = adjacencyMatrix
        self.graphNodes = {}
        self.graphEdges = {}

        if (len(self.graphAdjMat) > 0): #If the graph has nodes
            self.rows, self.columns = self.graphAdjMat.shape
        else: #For empty graphs, there are no rows and columns
            self.rows = 0
            self.columns = 0

        #Creates node objects for all nodes in graph
        for n in range(self.rows):
             node = self.Node(n, {})
             self.graphNodes[n] = node

        #For each node, find all edges
        for i in range(self.rows): 
            for j in range(self.columns): 
                    weight = self.graphAdjMat[i][j] 

                    if (weight != 0): #if a node is present, then there is an edge
                        #finds each node in edge
                        originalNode = self.graphNodes[i]
                        adjacentNode = self.graphNodes[j]

                        edgeID = createEdgeID(originalNode.getNodeID(), adjacentNode.getNodeID())

                        #adds a reference to the node's neighbour for both nodes
                        originalNode.addAdjacentNode(adjacentNode, weight)
                        adjacentNode.addAdjacentNode(originalNode, weight)

                        #create an entry in graphEdges dictionary that is the edge object between the nodes
                        self.graphEdges[edgeID] = self.Edge(edgeID, originalNode, adjacentNode, weight)

    def getNodes(self):
        """Return a list of all node objects in the graph"""
        return self.graphNodes.values()
    
    def getNodeFromID(self, nodeID):
        """Returns the node object associated with a nodeID"""
        return self.graphNodes[nodeID]
    
    def getEdgeFromID(self, edgeID):
        """Returns the edge object associated with an edgeID"""
        return self.graphEdges[edgeID]
    
    def getEdges(self):
        """Returns the dictionary of all edges in the graph and their associated edgeID"""
        return self.graphEdges
    
    def addNode(self, node):
        """
        Adds a reference to a node object to a graph
        Parameters:
            node: The node object that is being added to the graph
        """
        self.rows += 1
        self.columns += 1

        self.graphNodes[node.getNodeID()] = node #adds reference to graphNode dictionary

    def addEdgeToGraph(self, edge):
        """
        Adds a reference to an edge object to a graph
        Parameters:
            edge: The edge object that is being added to the graph
        """
        #finds the nodes associated with the edge
        firstNode = edge.getFirstNode()
        secondNode = edge.getSecondNode()

        #adds any nodes to the graph that are not already in the graph
        if firstNode not in self.graphNodes.values():
              self.addNode(firstNode)

        if secondNode not in self.graphNodes.values():
              self.addNode(secondNode)

        edgeID = edge.getEdgeID()
        #adds reference to edge object to graphEdges dictionary
        self.graphEdges[edgeID] = edge
             
    ###NETWORKX MODULE FEATURES###
    def createVisual(self, title):
        """Creates a visual representation of the graph"""
        G = self.createNetworkxGraph()
                        
        pos = nx.spring_layout(G, seed=10, k=2, iterations=100)

        weights = nx.get_edge_attributes(G, 'weight') #gets the edge weights

        nx.draw_networkx(G, pos, node_size=700, font_size=10, with_labels=True) #draws graph
        nx.draw_networkx_edge_labels(G, pos, edge_labels=weights, font_size=8) #adds on the labels for the edges
        plt.title(title)
        plt.show()

    def createNetworkxGraph(self):
        """Returns a graph set up using the networkx module, constructed using the existing edges in the graph object"""
        G = nx.Graph()

        for i in range(self.rows): 
            for j in range(self.columns): 
                    edgeID = createEdgeID(i, j) 

                    #if an edge is present in graph, add edge to new graph representation
                    if edgeID in self.graphEdges:
                        edge = self.graphEdges[edgeID]
                        edgeWeight = edge.getWeight()
                        G.add_edge(i, j, weight=edgeWeight)
        
        return G

    def getVerifiedMSTSum(self):
        """Returns the sum of edge weights of an MST found by the networkx module """
        G = self.createNetworkxGraph()

        #Boruvka algorithm isn't supported by networkx, so kruskal algorithm is used instead
        nxMST = nx.minimum_spanning_tree(G, algorithm="kruskal")
        nxEdges = nxMST.edges() #Finds all edges in the given MST
        sumEdgeWeights = 0

        #Finds the sum of edge weights
        for e in nxEdges:
            edgeID = createEdgeID(e[0], e[1])
            edge = self.getEdgeFromID(edgeID)
            weight = edge.getWeight()
            sumEdgeWeights += weight

        return sumEdgeWeights

class Component():
    """
    A component is a collection of nodes within a graph

    Attributes:
        nodes: A list of all node objects within a component
        adjacentNodes: Dictionary of nodes IDs that are adjacent to nodes within the component (but not in the component), and the associated edge weight
        edges: Dictionary of edge IDs within the component, and a list with their associated edge object and a weight [edge, weight]
    """
    def __init__(self, nodes):
        """Initialses a component"""
        self.nodes = nodes
        self.adjacentNodes = {}
        self.edges = {}

        for n in self.nodes:
            #Populates the adjacentNodes list
            adjacentToN = n.getAdjacentNodes()

            for adjTitle, weight in adjacentToN.items():
                    adjNode = graph.getNodeFromID(adjTitle)

                    #Node is only classed as adjacent if it is not already in the component
                    if adjNode not in self.nodes:
                        #Adds adjacent node to dictionary
                        self.adjacentNodes[n] = adjNode

                        #Adds edge to adjacent node to dictionary
                        edgeID = createEdgeID(n.getNodeID(), adjTitle)
                        edge = graph.getEdgeFromID(edgeID)
                        self.edges[edgeID] = [edge, weight]

    def getAdjacentNodes(self):
        """Returns the dictionary of all adjacent nodes to the component"""
        return self.adjacentNodes
        
    def getNodes(self):
        """Returns the list of all nodes within the component"""
        return self.nodes
        
    def getCheapestEdge(self):
        """Returns the cheapest edge object to an adjacent node within the component"""
        edgesAndWeights = self.edges.values() #List of [edge, weight]

        #Sorts by edge weight first
        #If 2 edges have the same weight, choose the edge with the smallest edgeID
        def sortingKey(edgeAndWeight):
            edge, weight = edgeAndWeight
            smallestNodeID = edge.getFirstNode().getNodeID()
            return (weight, smallestNodeID)
        
        cheapestEdge = min(edgesAndWeights, key=sortingKey)[0]

        #Returns the edge object
        return cheapestEdge

###BORUVKAS ALGORITHM###
def findMST(graph):
    """Used to find the minimum spanning tree for a given graph using Boruvkas algorithm
    
    Parameters:
        graph: The graph object to find the MST of
        returns: The MST graph object"""
    
    #MST starts out empty
    MST = Graph(np.array([]))

    components = []
    
    #To start, every node is a separate component
    nodes = graph.getNodes()
    for n in nodes:
        components.append(Component([n]))

    #The MST is complete when there is one singular component
    while len(components) > 1:
        cheapestEdges = []
    
        #For each component, find the cheapest edge
        for c in components:
            cheapestEdge = c.getCheapestEdge()
            
            #The edge is only selected if it has not already been used
            if (cheapestEdge.getUsedState() == False):
                cheapestEdges.append(cheapestEdge)
                cheapestEdge.setAsUsed()
                
        for edge in cheapestEdges:
            #Finds the components each node of the edge belongs to
            u, v = edge.getFirstNode(), edge.getSecondNode()
            compu = next(c for c in components if u in c.getNodes())
            compv = next(c for c in components if v in c.getNodes())

            #If a node in an edge from one component is in another component, then merge the 2 components
            if compu != compv: 
                MST.addEdgeToGraph(edge) #The edge is added to the MST

                newComponent = mergeComponents(compu, compv)

                components.remove(compu)
                components.remove(compv)

                components.append(newComponent)

        visualTitle = "Iteration with " + str(len(components)) + " components"
        MST.createVisual(visualTitle)
            
    return MST

###MISCELLANEOUS FUNCTIONS###
def createEdgeID(nodeATitle, nodeBTitle):
    """Creates a standardised edge ID used to identify an edge"""
    firstNode = min(nodeATitle, nodeBTitle)
    secondNode = max(nodeATitle, nodeBTitle)

    return str(firstNode) + '_' + str(secondNode)

def mergeComponents(comp1, comp2):
    """Combines two components by creating an entirely 2 components that contains each node present in either of the components"""
    comp1Nodes = comp1.getNodes()
    comp2Nodes = comp2.getNodes()

    #Nodes are only present in the component once
    newNodes = list(set(comp1Nodes) | set(comp2Nodes))

    return Component(newNodes)

def loadFromFile(filename):
    """
    Loads matrices in from a file to be used to construct graphs

    Parameters:
        filename: The filename of the file that contains the stored matrices
        returns: A list of the np.array matrices from the specified file 
    """
    matrices = []
    
    with open(filename, 'r') as f:
        matrix = []
        for line in f:
            line = line.strip() 

            if line.startswith('Matrix'): #Don't save line
                if matrix: #Save existing matrix and reset
                    matrices.append(np.array(matrix))
                    matrix = []
            elif line: #Don't save empty lines
                #Get list of integers
                matrix.append([int(x) for x in line.split()])
        
        if matrix: #Add final matrix
            matrices.append(np.array(matrix))
    
    return matrices

##MAIN FUNCTION##
def main():
    #Graph must be undirected (adjMatrix must be symmetrical across the diagonal)
    #Defines a range of graphs that are used for testing 
    testingMatrices = loadFromFile("matrices.txt")

    #Allows graph to be accessed by all functions
    global graph

    #Applies algorithm to all testing graphs
    for i in range(len(testingMatrices)):
        adjMatrix = testingMatrices[i]

        graph = Graph(adjMatrix)
        graph.createVisual("Original Graph " + str(i+1))

        #Finds the sum of weights of the MST found by the networkx module
        validSumEdgeWeights = graph.getVerifiedMSTSum()

        #Finds MST using the Boruvka algorithm implemented here
        MST = findMST(graph)
        FinalEdges = MST.getEdges()
        
        #Finds the sum of weights of the MST found using the Boruvka algorithm
        sumEdgeWeights = 0
        for e in FinalEdges:
            edge = graph.getEdgeFromID(e)
            weight = edge.getWeight()
            sumEdgeWeights += weight

        #Checks the validitiy of the MST
        #If our MST has the same sum weights as networkx's MST, then this MST is also a minimum
        if validSumEdgeWeights == sumEdgeWeights:
            print("MST produced for Matrix " + str(i+1) + " is valid.")
        else:
            print("MST produced for Matrix " + str(i+1) + " is invalid.")

        #Prints final edges in our MST
        finalEdgesStr = "Final edges are: "
        for e in FinalEdges:
            finalEdgesStr += str(e) + ", "
        print(finalEdgesStr)
        print()

if __name__ == "__main__":
    main()