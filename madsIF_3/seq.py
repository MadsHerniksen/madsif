from note import Note
import numpy as np 
from out import MIDIOUT
class Seqcenser:
	def __init__(self, out):
		self.lastNote = 60
		self.noteTime = [0,0]
		self.fristNote = 60
		self.noteOn = []
		self.notesDown  = []
		self.lengt = 16
		self.count = 0
		self.x = 0
		self.y = 0
		self.div = 12
		self.divNumber = 2
		self.divTimes = [[6,4] ,[8,3] ,[12,4], [16,3], [24,4], [32,3] ,[48,4],[64,3],[96,4]]
		self.notesInSeq = []
		self.play = False
		self.Modes = "note", "ratit"
		self.rec= False
		self.canPlay = True
		self.notetime = 0;
		self.noteON = False;
		self.hasrolled = 0
		self.barNumber = 0
		self.maxbar = 0
		self.bar1 = []
		self.bar2 = []
		self.bar3 = []
		self.bar4 = []
		self.bar5 = []
		self.bar6 = []
		self.bar7 = []
		self.bar8 = []
		self.bars = []
		self.bar9 = []
		self.bar10 = []
		self.bar11 = []
		self.bar12 = []
		self.bar13 = []
		self.bar14 = []
		self.bar14 = []
		self.bar15 = []
		self.bar16 = []
		self.timeSeq = []
		self.bars.append(self.bar1)
		self.bars.append(self.bar2)
		self.bars.append(self.bar3)
		self.bars.append(self.bar4)
		self.bars.append(self.bar5)
		self.bars.append(self.bar6)
		self.bars.append(self.bar7)
		self.bars.append(self.bar8)
		self.bars.append(self.bar9)
		self.bars.append(self.bar10)
		self.bars.append(self.bar11)
		self.bars.append(self.bar12)
		self.bars.append(self.bar13)
		self.bars.append(self.bar14)
		self.bars.append(self.bar15)
		self.bars.append(self.bar16)
		
		
		self.fillBars()
		
		#self.callback = self.changeLastNote(60)
		self.midi =out
	
	def getrepits(self, val):
		if val == 3:
			if self.divNumber % 2 == 1:
				return 2
			else:
				return val
		else:
			return val
		
	
	def fillBars(self):
		for bar in self.bars:
			for _ in range(4):
				self.timeSeq.append(0)
				bar.append([Note(60), Note(60), Note(60),Note(60)])
		
	def changeLastNote(self, note):
		if note != self.lastNote:
			self.lastNote = note
		if self.rec:
			self.noteTime[0] = int(self.y)
			self.noteTime[1] = int(self.x)
			
			#print(self.lastNote)
	def playNoteOn(self, note, vel):
		if self.play == False:
			self.midi.sendNoteOn(note, vel)
		elif self.rec:
			self.midi.sendNoteOn(note, vel)
	def playNoteOff(self, note):
		self.midi.sendNoteOff(note)
	def stop(self):
		self.play = False
		for note in self.noteOn: 
			self.midi.sendNoteOff(note)
		self.noteOn.clear()
		self.stopChord()
		self.notesDown.clear()
	def changeSeq(self, value, index):
		if(self.bars[self.barNumber][index].value != value):
			self.bars[self.barNumber][index].value = value
	def start(self):
		self.x = 0
		self.y = 0
		self.count = 0
		self.notetime = 0
		#self.stopChord()
		if self.bars[self.barNumber][0][0].aktiv == True:
			self.playChord2()
	def calcFristNote(self):
		for i in range(4):
			for t in range(4):
				if self.bars[0][i][t].aktiv == True and self.bars[0][i][t].value != 144:
					self.fristNote = int(self.bars[0][i][t].value)
					return

	def playChord(self):
		if len(self.notesDown) > 0:
			for note in range(len(self.notesDown)):
				noteToPlay = self.fristNote + (self.notesDown[note] - self.fristNote) - (self.fristNote - self.bars[self.barNumber][self.y][self.x].value) 
				self.noteOn.append(noteToPlay)
				self.midi.sendNoteOn(noteToPlay, self.bars[self.barNumber][self.y][self.x].vel)
	def playChord2(self):
		if len(self.notesDown) > 0 and not self.rec:
			frit_note = self.fristNote
			antal_notes = len(self.notesDown) 
			seq = self.bars[self.barNumber][self.y][self.x]
			self.hasrolled = self.hasrolled + 1
			if seq.value != 144:
				for note_idx in range(antal_notes):
					noteToPlay = frit_note + (self.notesDown[note_idx] - frit_note) - (frit_note - seq.value) 
					self.noteOn.append(noteToPlay)
					self.midi.sendNoteOn(noteToPlay, seq.vel)
		self.noteON = True
	def clacNestStep(self):
		x = self.x
		y = self.y
		if y > 2 and x > 2:
			return 0, 0
		elif y == 3 and x < self.divTimes[self.divNumber][1] -1:
			return y , x +1
		elif x == self.divTimes[self.divNumber][1] - 1 and y < 3:
			return y +1 , 0 
		else: 
			return y, x + 1
	def stopChord(self):
		y , x = self.clacNestStep()
		if len(self.noteOn) > 0:
			seq = self.bars[self.barNumber][y][x]
			seqNow = self.bars[self.barNumber][self.y][self.x]
			if self.getrepits(seqNow.repit) != 1 and  self.getrepits(seqNow.repit) != self.hasrolled  and seqNow.aktiv:
				for note in self.noteOn: 
					self.midi.sendNoteOff(note)
				self.noteOn.clear()			
			if seq.value != 144 and seq.aktiv or not seq.aktiv: 
				for note in self.noteOn: 
					self.midi.sendNoteOff(note)
				self.noteOn.clear()
				self.hasrolled = 0
		self.noteON = False
	def stopNote(self, note):
		noteToStop = note - (self.fristNote - self.bars[self.barNumber][self.y][self.x].value)
		self.noteOn.remove(noteToStop)
		self.midi.sendNoteOff(noteToStop)
	def go(self):
		self.count = self.count + 1
		self.notetime = self.notetime + 1
		newdiv = int(self.divTimes[self.divNumber][0] / self.getrepits(self.bars[self.barNumber][self.y][self.x].repit) / 2)
		if self.noteON and self.notetime  == newdiv:
			self.stopChord()
			self.notetime = 0
			#self.hasrolled = 0
		if not self.noteON and self.notetime  == newdiv:
			if self.bars[self.barNumber][self.y][self.x].aktiv:
				self.playChord2()
				self.notetime = 0

		if self.count == self.divTimes[self.divNumber][0]:
			if self.bars[self.barNumber][self.y][self.x].value != 144:
				self.hasrolled = 0 
			#self.hasrolled = 0
			self.notetime = 0
			#self.callback()
			self.canPlay = False
			self.count = 0
			self.x  = self.x + 1
			if self.x >= self.divTimes[self.divNumber][1]:
				self.x = 0
				self.y = self.y + 1
				if self.y == 4:
					if self.maxbar > self.barNumber:
						self.barNumber = self.barNumber + 1
					else:
						self.barNumber = 0 
					self.y = 0
			

			self.setOnRec()
		
	def setOnRec(self):
		if not self.bars[self.barNumber][self.y][self.x] == int(self.lastNote) and len(self.notesDown) > 0 and self.rec == True:
			if self.noteTime[0] == self.y and  self.noteTime[1] == self.x:
				self.bars[self.barNumber][self.y][self.x].value = int(self.lastNote)
				self.bars[self.barNumber][self.y][self.x].aktiv = True 
				self.calcFristNote()
			else:
				self.bars[self.barNumber][self.y][self.x].value = 144
				self.bars[self.barNumber][self.y][self.x].aktiv = True 
			

