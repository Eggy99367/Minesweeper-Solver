# ==============================CS-199==================================
# FILE:			MyAI.py
#
# AUTHOR: 		Justin Chung
#
# DESCRIPTION:	This file contains the MyAI class. You will implement your
#				agent in this file. You will write the 'getAction' function,
#				the constructor, and any additional helper functions.
#
# NOTES: 		- MyAI inherits from the abstract AI class in AI.py.
#
#				- DO NOT MAKE CHANGES TO THIS FILE.
# ==============================CS-199==================================

from AI import AI
from Action import Action
import time

# class Action (Enum):
# 	LEAVE = 0
# 	UNCOVER = 1
# 	FLAG = 2
# 	UNFLAG = 3

class Tile:
	def __init__(self, n_count):
		self.state = '.'
		self.covered = n_count
		self.flagged = 0
		self.visible = False
		self.inList = False
	
	def restAreSafe(self):
		return type(self.state) is int and self.state - self.flagged == 0

	def restAreBomb(self):
		return type(self.state) is int and self.state - self.flagged == self.covered

class Board:
	def __init__(self, rows, cols):
		self._rows = rows
		self._cols = cols
		self._board = []
		for i in range(rows):
			self._board.append([])
			for j in range(cols):
				n_count = 8
				top_or_bottom = (i == 0) or (i == rows - 1)
				left_or_right = (j == 0) or (j == cols - 1)
				if(top_or_bottom and left_or_right):
					n_count = 3
				elif(top_or_bottom or left_or_right):
					n_count = 5
				self._board[i].append(Tile(n_count))
	
	def updateBoard(self, action: int, pos_x: int, pos_y: int, result: int):
		if(action == AI.Action.UNCOVER): # Uncover
			self.setUncover(pos_x, pos_y, result)
		elif(action == AI.Action.FLAG): # Flag
			self.setFlag(pos_x, pos_y)
		elif(action == AI.Action.UNFLAG): # Unflag
			self.setUnflag(pos_x, pos_y)
	
	def getNeighbor(self, pos_x: int, pos_y: int):
		trans = [0, 1, 0, -1, -1, 1, 1, -1, 0]
		for i in range(8):
			new_x = pos_x + trans[i]
			new_y = pos_y + trans[i + 1]
			if((new_x < 0 or new_x >= self._rows) or (new_y < 0 or new_y >= self._cols)):
				continue
			yield (new_x, new_y)

	def setUncover(self, pos_x: int, pos_y: int, result: int):
		if(self._board[pos_x][pos_y].state == '.'):
			self._board[pos_x][pos_y].state = result
			for x, y in self.getNeighbor(pos_x, pos_y):
				self._board[x][y].covered -= 1
			self.setVisible(pos_x, pos_y)
		else:
			raise ValueError("cannot Uncover a tile that is not a '.'.")

	def setFlag(self, pos_x: int, pos_y: int):
		if(self._board[pos_x][pos_y].state == '.'):
			self._board[pos_x][pos_y].state = '?'
			for x, y in self.getNeighbor(pos_x, pos_y):
				self._board[x][y].covered -= 1
				self._board[x][y].flagged += 1
		else:
			raise ValueError("cannot Flag a tile that is not a '.'.")	

	def setUnflag(self, pos_x: int, pos_y: int):
		if(self._board[pos_x][pos_y].state == '?'):
			self._board[pos_x][pos_y].state = '.'
			for x, y in self.getNeighbor(pos_x, pos_y):
				self._board[x][y].covered -= 1
				self._board[x][y].flagged += 1
		else:
			raise ValueError("cannot Unflag a tile that is not a '?'.")

	def setVisible(self, pos_x: int, pos_y: int):
		self._board[pos_x][pos_y].visible = True
		for x, y in self.getNeighbor(pos_x, pos_y):
			self._board[x][y].visible = True

	def checkSimulateValidity(self, boarders):
		for x, y in boarders:
			bomb = 0
			covered_tiles = 0
			for n_x, n_y in self.getNeighbor(x, y):
				if(self._board[n_x][n_y].state in ("?", "X")):
					bomb += 1
				elif(self._board[n_x][n_y].state == '.'):
					covered_tiles += 1
			if(bomb > self._board[x][y].state or covered_tiles < self._board[x][y].state - bomb):
				return False
		return True

	def simulateAsSafe(self, pos, boarders):
		self._board[pos[0]][pos[1]].state = "O"
		return self.checkSimulateValidity(boarders)
	
	def simulateAsBomb(self, pos, boarders):
		self._board[pos[0]][pos[1]].state = "X"
		return self.checkSimulateValidity(boarders)

	def resetSimulate(self, pos):
		self._board[pos[0]][pos[1]].state = "."

class Node:
	def __init__(self, score: float, action, next_n = None):
		self._score = score
		self._action = action
		self._next = next_n
	
	def getScore(self):
		return self._score

	def getAction(self):
		return self._action

	def getNext(self):
		return self._next

	def setNext(self, next_n):
		self._next = next_n

class LinkedList:
	def __init__(self):
		self._head = None
		self._size = 0

	def size(self):
		return self._size

	def empty(self):
		return self._size == 0
	
	def insertAction(self, score: float, action):
		self._size += 1
		newNode = Node(score, action)
		if(self._head is None):
			self._head = newNode
			return
		if(self._head._score > score):
			newNode._next = self._head
			self._head = newNode
			return
		cur = self._head
		while(cur._next is not None):
			if(cur._next._score > score):
				newNode._next = cur._next
				cur._next = newNode
				return
			cur = cur._next
		cur._next = newNode
	
	def getFront(self):
		target = self._head
		self._head = self._head._next
		self._size -= 1
		return target

class MyAI( AI ):
	def __init__(self, rowDimension, colDimension, totalMines, startX, startY):
		# switch rowDimension and colDimension to make it easier for me to access
		self._rows = colDimension
		self._cols = rowDimension
		self._board = Board(self._rows, self._cols)
		
		self._totalMines = totalMines
		self._remainingMines = totalMines
		self._remainingTiles = rowDimension * colDimension - 1
		self._lastX = startX
		self._lastY = startY
		self._lastAction = AI.Action.UNCOVER

		self._actionList = LinkedList()

		self._start_time = time.time()
		self._time_limit = 20
		if(colDimension * rowDimension >= 480 and totalMines >= 99):
			self._time_limit = 60
		

	def updateBoard(self, result):
		self._board.updateBoard(self._lastAction, self._lastX, self._lastY, result)

	def makeRecord(self, action: Action):
		self._lastAction = action.getMove()
		self._lastX = action.getX()
		self._lastY = action.getY()
		self._board._board[self._lastX][self._lastY].inList = False
		self._remainingTiles -= 1
		if(self._lastAction == AI.Action.FLAG):
			self._remainingMines -= 1

	def computeActions(self):
		for pos_x in range(self._rows):
			for pos_y in range(self._cols):
				tile = self._board._board[pos_x][pos_y]
				if tile.visible and (tile.covered > 0):
					if tile.restAreSafe():
						for x, y in self._board.getNeighbor(pos_x, pos_y):
							if(not self._board._board[x][y].inList and self._board._board[x][y].state == '.'):
								self._actionList.insertAction(-1, Action(AI.Action.UNCOVER, x, y))
								self._board._board[x][y].inList = True
					elif tile.restAreBomb():
						for x, y in self._board.getNeighbor(pos_x, pos_y):
							if(not self._board._board[x][y].inList and self._board._board[x][y].state == '.'):
								self._actionList.insertAction(-1, Action(AI.Action.FLAG, x, y))
								self._board._board[x][y].inList = True

	def setRestSafe(self):
		temp = []
		for pos_x in range(self._rows):
			for pos_y in range(self._cols):
				if(not self._board._board[pos_x][pos_y].inList and self._board._board[pos_x][pos_y].state == '.'):
					temp.append((pos_x, pos_y))
					self._actionList.insertAction(-1, Action(AI.Action.UNCOVER, pos_x, pos_y))
					self._board._board[pos_x][pos_y].inList = True	
	
	def interateList(self, lst):
		for i in range(len(lst)):
			temp = lst[0]
			lst[0] = lst[i]
			lst[i] = temp
			yield lst
	
	def simulate(self):
		visibles = []
		boarders = []
		for pos_x in range(self._rows):
			for pos_y in range(self._cols):
				tile = self._board._board[pos_x][pos_y]
				if tile.visible and tile.state == '.':
					visibles.append((pos_x, pos_y))
					for x, y in self._board.getNeighbor(pos_x, pos_y):
						if(type(self._board._board[x][y].state) is int and (x, y) not in boarders):
							boarders.append((x, y))
		
		for i_visibles in self.interateList(visibles):
			if(self._board.simulateAsBomb(visibles[0], boarders)):
				bomb_is_possible = self.run_simulation(visibles[1:], boarders)
				self._board.resetSimulate(visibles[0])
				if(not bomb_is_possible):
					self._actionList.insertAction(-1, Action(AI.Action.UNCOVER, i_visibles[0][0], i_visibles[0][1]))
					return
			self._board.resetSimulate(visibles[0])
			if(self._board.simulateAsSafe(visibles[0], boarders)):
				safe_is_possible = self.run_simulation(visibles[1:], boarders)
				self._board.resetSimulate(visibles[0])
				if(not safe_is_possible):
					self._actionList.insertAction(-1, Action(AI.Action.FLAG, i_visibles[0][0], i_visibles[0][1]))
					return
			self._board.resetSimulate(visibles[0])

		#guessing
		posibilities_of_bomb = []
		min_idx = 0
		min_posibility = 1
		for i in range(len(visibles)):
			if(len(posibilities_of_bomb) <= i):
				posibilities_of_bomb.append(0)
			x, y = visibles[i]
			for n_x, n_y in self._board.getNeighbor(x, y):
				n_tile = self._board._board[n_x][n_y]
				if(type(n_tile.state) is not int):
					continue
				posibility = (n_tile.state - n_tile.flagged) / n_tile.covered
				posibilities_of_bomb[i] = max(posibilities_of_bomb[i], posibility)
			if(posibilities_of_bomb[i] < min_posibility):
				min_idx = i
				min_posibility = posibilities_of_bomb[i]
		self._actionList.insertAction(-1, Action(AI.Action.UNCOVER, visibles[min_idx][0], visibles[min_idx][1]))
		
				


	def run_simulation(self, visibles, boarders):
		if(len(visibles) == 0):
			return True
		if(self._board.simulateAsBomb(visibles[0], boarders)):
			bomb_is_possible = self.run_simulation(visibles[1:], boarders)
			self._board.resetSimulate(visibles[0])
			if(bomb_is_possible):
				return True
		self._board.resetSimulate(visibles[0])
		if(self._board.simulateAsSafe(visibles[0], boarders)):
			bomb_is_possible = self.run_simulation(visibles[1:], boarders)
			self._board.resetSimulate(visibles[0])
			if(bomb_is_possible):
				return True
		self._board.resetSimulate(visibles[0])
		return False
		
			


		
	def getAction(self, number: int) -> "Action Object":
		self.updateBoard(number)
		while(1):
			if(self._remainingMines == self._remainingTiles):
				return Action(AI.Action.LEAVE)
			if(self._remainingTiles != 0 and self._remainingMines == 0):
				self.setRestSafe()
			if((time.time() - self._start_time) > self._time_limit):
				return Action(AI.Action.LEAVE)
			if(not self._actionList.empty()):
				action = self._actionList.getFront().getAction()
				self.makeRecord(action)
				return action
			self.computeActions()
			if(self._actionList.empty()):
				if(self._remainingTiles == 0):
					return Action(AI.Action.LEAVE)
				self.simulate()
				if(self._actionList.empty() and self._remainingMines != 0):
					return Action(AI.Action.LEAVE)

