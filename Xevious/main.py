#!python3
''' *********PYHONISTA XEVIOUS 2026*******
# Description:
	- Remake of Namco's 1982 classic arcade game using python in Pythonista App. Built natively on and for Iphone 14 Pro Max. Should function on any phone unedited but with scrceen issues. 
## TODO:
	+ DONE: Should saucers shoot lasers?
	+ Should Turrets fire bombs 
	+ DONE: make adaptable to any phone screen size 
	+ DONE: limit solavou to screen limits
	+ why transparent png not transparent
	+ make saucer spin with subtext in move_saucer
	+ add volume, skill level, etc?
	+ add bigger Boss Explosion
	+ any other way to map Turret Location
	+ Pause all lasers and saucer launch until Solavou is ready to go

		
## Definitions (What the What?!):
	* WHAT'S THE DIFF?! Maybe just game_over?!
	* game_over - Initial condition bkgnd not scrolling, and after 3 Solavou deaths, game over but still scrolling
	* game_started - After initial push , theme plays, text fades
	* WHAT'S THE DIFF?! Should i combine?!
	* game_cleanup() - immediately after last death, manage highscore, fadein display msgs, 
	* start_over() - right at start (coins inserted), fade text, reset map, add player lives, 
'''

from scene import *
import sound
import random
import math
A = Action
import ui
import time
import console
from PIL import Image as PILImage
from numpy import arange
SCREEN_SIZE = get_screen_size()
WIDTH, HEIGHT = SCREEN_SIZE[0],SCREEN_SIZE[1]

class Solavou_Lives (SpriteNode):
	""" Solavou is the name of main spaceship. Solavou_Lives is the drawing of lives left  bottom left of game and solacou_lives is the number of lives left in the game. """	
	# Maintain player number of lives
	# Add Solavou Lives graphic
	def __init__(self,**kwargs):
		img= Texture(ui.Image.named('spc:PlayerLife1Red'))
		img.filter = 'nearest'
		SpriteNode.__init__(self,img,**kwargs)
		
class Solavou (SpriteNode):
	''' Main player Sprite '''
	def __init__(self, **kwargs):
		img = Texture(ui.Image.named('images/IMG_0284.PNG'))
		SpriteNode.__init__(self, img, **kwargs)
		self.destroyed = False
		

class FlyingBoss (SpriteNode):
	''' End level Boss: flys with terrain side to side firing random laser balls with collision detection, life status, different bkgnd music, big explosion. '''
	def __init__(self, **kwargs):
		img = Texture(ui.Image.named('images/IMG_0304.PNG'))
		SpriteNode.__init__(self, img, **kwargs )
#   self.destroyed = False
#   self.is_active = False
	''' lasers within (or child of) spritenode inherit parent node attributes like x poition. Such that lasers followed Sprite.
	'''
# boss_powerbar()
	def boss_powerbar(self):
		'''Boss powerbar showing health of the Boss Suacer. Self healing at random intervals'''
		self.background_color = '#2c3e50'
		
		# Max dimensions for the power bar
		self.bar_width = 250
		self.bar_height = 20
		self.max_power = 100
		self.current_power = 100
#   self.boss_spawned = False

		# 1. Background Frame (Container)
		# Using a rounded rectangle for a smooth UI appearance
		bg_shape = ui.Path.rounded_rect(0, 0, self.bar_width, self.bar_height, 5)
		self.bar_bg = ShapeNode(bg_shape, color='#7f8c8d')
		self.bar_bg.position = (self.size.width / 2 -125, self.size.height - 130)
		self.add_child(self.bar_bg)
		
		# 2. Foreground Fill Bar
		# Pure color block that stretches to reflect current power status
		fill_shape = ui.Path.rect(0, 0, self.bar_width, self.bar_height)
		self.bar_fill = ShapeNode(fill_shape, color='#2ecc71')
		
		# CRITICAL: Anchor to the center-left edge so scaling only affects the right side
		self.bar_fill.anchor_point = (0, 0.5)
		
		# Shift the fill bar's local position to align properly with the background container
		self.bar_fill.position = (-self.bar_width / 2, 0)
		self.bar_bg.add_child(self.bar_fill)
		
	def take_damage(self,sender,amount):
		self.boss_explosion()
		self.boss_explosion()
		self.boss_explosion()
		self.current_power -= amount
		if self.current_power <= 0:
			self.current_power = 0
			self.boss_destoyed(sender)
		self.update_power_bar()
		
	def repair_damage(self):
		if self.current_power<=95:
			self.current_power+=5
			self.update_power_bar()
			
	def update_power_bar(self):
		# Calculate ratio
		ratio = max(0.0, min(1.0, self.current_power / self.max_power))
		
		# Animate or instantly scale the width
		self.bar_fill.x_scale = ratio
		
		# Optional: Dynamic color shifting (Green -> Yellow -> Red)
		if ratio > 0.5:
			self.bar_fill.color = '#2ecc71' # Green
		elif ratio > 0.2:
			self.bar_fill.color = '#f1c40f' # Yellow
		else:
			self.bar_fill.color = '#e74c3c' # Red
			
	def move_boss(self,sender):
		boss_list = [Action.move_to(100,730,6)]
		for c in range(0,20):
			new_action = Action.move_to(random.random()*WIDTH, 730,6)
			boss_list.append(new_action)
		boss_list.append(Action.move_to(-100,730,6))
		sender.boss.run_action(Action.repeat_forever(Action.sequence(boss_list)))
		
	def boss_destoyed(self,sender):
		seq=('arcade:Explosion_1','arcade:Explosion_2','arcade:Explosion_3','arcade:Explosion_4','arcade:Explosion_5','arcade:Explosion_6','arcade:Explosion_7')
		for idx in range(0,len(seq)):
			sound.play_effect(seq[idx])
		# TODO make a big explosion here
		# Sequence of different explosions?
		# Run through seq placing explosions around boss body? 
		# Fade boss and maybe run boss explosion multiple times. BELOW is not doing as expected!!!
		self.boss_explosion()
		self.boss_explosion()
		self.boss_explosion()
		
		self.remove_from_parent()
		sender.boss_spawned = False
			
	def boss_explosion(self):
		# Generate a random position relative ONLY to the boss's center
		rx = random.randint(-70, 70)
		ry = random.randint(-70, 70)
		
		# Create the explosion sprite
		explosion = SpriteNode('shp:Explosion01', position=(rx, ry),scale=0.1)
		sound.play_effect('arcade:Explosion_1')
		
		# CRITICAL STEP: Add it as a child of the boss
		# Because it is a child, it automatically inherits the boss's movement
		self.add_child(explosion)
		
		# 4. Animate the explosion scaling up, fading out, and then deleting itself
		seq = [Action.scale_to(0.5, 2), Action.fade_to(0, 2), Action.remove()]
		explosion.run_action(Action.sequence(seq))
# End Flying Boss Class
	
class FlyingSaucer (SpriteNode):
	# Multiple groups of enemies. Each group different path. slight variations with each group
	
	def __init__(self, **kwargs):
		# image is 8 sep images of a flying saucer, horizontal on outside and vert in 5th position
		seq=[]
		img = Texture(ui.Image.named('images/IMG_0312.PNG'),Size=500).subtexture((0,0,0.125,1))
		SpriteNode.__init__(self, img, **kwargs)
		self.destroyed = False
		
	def move_saucer(self,sender,idx,offset):
		seq=[]
		# random distance accross screen width
		end_range = random.randint(180,250)
		# random outcome for right left entry
		if end_range % 2:
			for x in range(0, end_range , 6):
				radians=math.radians(x)
				new_action= Action.move_to(math.sin(radians)*300, (offset-3*x))
				seq.append(new_action)
		else:
			for x in range(0, end_range,6):
				radians=math.radians(x)
				new_action= A.move_to(WIDTH-math.sin(radians)*300, (offset-3*x))
				seq.append(new_action)
		seq.append(Action.remove()) 
		sender.saucers[idx].run_action(Action.sequence(seq))
# End Flying_saucer Class

class MyScene (Scene):
	''' Main block to run game is the Scene class.
	Want:
	+ All saucers on screen, not scrolling and no theme or background music. game not started. game over true
	+ first press, scrolling started, game over false, theme plays followed by background music, add player lives, monitor deaths, fade titles
	+ after 3 deaths, game over true, keep scrolling and kill bkgd music, put titles back up, but keep enemies etc going
	+ next press stop bkgd music explicitly, game started = False, then repeat to first press above overwriting unchanged as needed
	'''
	def setup(self):
		self.scrolling=False
		# First add background
		#BG Image IMG_0278.PNG=(1024.00, 2900.00); iPhone Xr=(375.0 812.0)
		#iPhone 14xPro (430,932) chg scale 1.6->1.8
		self.sprite = SpriteNode(Texture(ui.Image.named('images/IMG_0278.PNG')),position=(0,0), anchor_point = (0.5,0.0),scale=1.8,speed=0.5)
		self.add_child(self.sprite)
		
		''' Long way of placing static enemies. find map locations from print() outputs, translated by point_from_scene(),put into a list and use a for loop to make all sprites. 
		'''
		self.turrets=[]
		self.turret_pos=[(113,777),(110,1034),(144,1130),(160,1208),(120,1515),(136, 2306)]
		self.turret_reset()
		
		self.speed = 1
		self.lasers=[]
		self.bombs=[]
		self.game_over = True
		self.started=False
		self.explosion_index=0
		self.solavou_lives=6 # why diff from class
		self.lives=[]
		self.saucers=[]
		
		self.saucer_spawned = False
		self.boss_spawned = False
		self.boss_lasers=[]
		self.saucer_lasers=[]
		self.score = 0
		self.highscore_val = self.load_highscore()
		
		self.restart_setup()
		
		self.allow_touch = True
		
		# Add Solavou
		self.solavou= Solavou(position=(self.size.w/2,self.size.h/2-50),scale=1,anchor_point=(0.5,0.02),speed=3.2,blend_mode=BLEND_NORMAL, alpha=1.0)
		self.add_child(self.solavou)

		# Add "Player Up"
		self.playerup = LabelNode('1 UP', position=(45, self.size.h-40), font = ('Copperplate', 20))
		self.add_child(self.playerup)
		
		#add score label
		self.score_label = LabelNode('0', position=(40, self.size.h-70),font = ('Copperplate', 20))
		self.add_child(self.score_label)
		
		# Add "Highscore"
		self.highscore = LabelNode('HIGH SCORE', position=(self.size.w/2, self.size.h-70), font = ('Copperplate', 20))
		self.add_child(self.highscore)
		
		# Add "Highscore" loaded
		self.highscore_node = LabelNode(str(self.highscore_val), position=(self.size.w/2, self.size.h-90), font = ('Copperplate', 20))
		self.add_child(self.highscore_node)
		
		# Actual bomb: added to parent at push
		self.bomby=SpriteNode(Texture(ui. Image.named('shp:sparkle')), position=(self.size.w/2,self.size.h/2-50),scale=0.5)
		
		# Bomb end position Cross: added later
		self.bomb_target= SpriteNode(Texture(ui.Image.named('images/IMG_0285.PNG')), position=(self.size.w/2,self.size.h/2-50),scale=1)
		
		#add title
		self.xevious = SpriteNode(Texture(ui.Image.named('images/IMG_0279.PNG')),position=(self.size.w/2,self.size.h/2+40),x_scale=0.3,y_scale= 0.3)
		self.add_child(self.xevious)
		
	def resume_touches(self):
		''' Fix for touch interrupting game over sequence '''
		self.allow_touch = True
		
	def load_highscore(self):
		try:
			with open('.XeviousHighscore', 'r') as f:
				return int(f.read())
		except:
			return 0
	def turret_reset(self):
		for pos in self.turret_pos:
			turret = SpriteNode(Texture(ui.Image.named('images/IMG_0309.PNG')).subtexture((0.34,0,.16,1)),scale=3)
			turret.position=pos
			self.sprite.add_child(turret)
			self.turrets.append(turret)
			
	def restart_setup(self):
		''' Start and Re-start-only Items Run initially always, and at every restart
		'''
		# Add Lives bottom left screen
		for i in range(0,self.solavou_lives):
			self.lives.append (Solavou_Lives(position=(30+30*i, 40),parent=self, scale = 0.8))
			
		# Add "Insert Coins"
		self.insertcoins = LabelNode('INSERT COINS', position=(self.size.w/2, self.size.h/2-80), font = ('Copperplate',24))
		self.add_child(self.insertcoins)
		
		# Add "Namco"
		self.namco = LabelNode('\u00a9'+'   1982 NAMCO LTD.', position=(self.size.w/2, self.size.h/2-120), font = ('Copperplate',24))
		self.add_child(self.namco)
		
		# Add "P right"
		self.pright = LabelNode('\u2117', position=(self.size.w/2-102, self.size.h/2-122), font = ('Copperplate',18))
		self.add_child(self.pright)
		
	def did_change_size(self):
		pass
		
	def stop(self):
		sound.stop_all_effects()
	
	def update(self):
		''' run once per frame approx'''
		if self.game_over:
			return 
		self.check_saucer_collisions()
		self.check_laser_collisions()
		self.check_bomb_collisions()
		if len(self.saucers) == 0:
			self.saucer_spawned = False
		# higher number increase enemy frequency
		if random.random() < 0.03* self.speed:
			self.spawn_saucer()
			if self.boss_spawned:
				self.shoot_boss_laser()
			self.shoot_saucer_laser()
		for saucer in list(self.saucers):
			if not saucer.parent:
				self.saucers.remove(saucer)

		self.score_label.text = str(self.score)
		
	def touch_began(self, touch):
		if not self.allow_touch:
			return 
		self.game_over = False
		# conditions for restart
		if not self.started and self.scrolling:
			sound.play_effect('music/xeviousTheme.caf')
			self.xevious.run_action(Action.sequence( [Action.fade_to(0,6),Action.call(play_norm)]))
			self.started = True
			# remove game over
			self.end_label.remove_from_parent()
			# remove copy
			self.namco.run_action(Action.fade_to(0,3))
			self.pright.run_action(Action.fade_to(0,3))
			self.insertcoins.run_action(Action.fade_to(0,3))
			self.start_over()
		# conditions for initial start
		if (not self.started):
			# Play bkgd music after Title fade
			self.xevious.run_action(Action.sequence( [Action.fade_to(0,6),Action.call(play_norm)]))
			self.started=True
		self.insertcoins.run_action(Action.fade_to(0,3))
		self.namco.run_action(Action.fade_to(0,3))
		self.pright.run_action(Action.fade_to(0,3))
		self.insertcoins.run_action(Action.fade_to(0,3))
		if self.scrolling == False:
			sound.play_effect('music/xeviousTheme.caf')
			self.scroll_background()
		if touch.location[1] >= self.size.h/4:
			self.shoot_laser()
		else:
			self.shoot_bomb()
#			print(self.sprite.point_to_scene(self.solavou.position),'')
# Use below print to find turret locations
#					print(self.sprite.point_from_scene(self.solavou.position))
	def touch_moved(self, touch):
		''' Move Solavou within screen limits '''
		if self.solavou.destroyed==True:
			return[0]
		# Use screen size to limit solavou movement
		# todo change to variable 
#		x,y=get_screen_size()
		if (self.solavou.position[0] >= WIDTH):			
			self.solavou.run_action(Action.move_by(-1,0,0.0))
			return 
		elif (self.solavou.position[0] <=0):
			self.solavou.run_action(Action.move_by(1,0,0.0))		
			return 
		#calculate solavou move based on touch
		init_position= touch.prev_location
		new_position=touch.location
		delta_position=(new_position-init_position)
		self.solavou.run_action(Action.move_by(delta_position[0],delta_position[1],0.0))
		
	def touch_ended(self, touch):
		pass

	def spawn_saucer(self):
		if self.saucer_spawned == True:
			return
		if self.solavou.destroyed==True:
			return 
		# empty saucers
		self.saucers=[]
		# This init position may be overwritten by move_saucer sinewave action causing jumps across screen
		pos=(-10,self.size.h-random.randrange(12,600,2))
		self.saucer_spawned = True
		# 932 height of iphone 14pro, variables in range deprecated
		offset = (random.randrange(500,932,50))
		for i in range(0,5):
			saucer_temp= FlyingSaucer(position=pos,parent=self, scale = 2.0,speed= 8-i)
			self.saucers.append(saucer_temp)
			self.saucers[i].destroyed = False
			self.saucers[i].move_saucer(self,i,offset)
		
	
	def spawn_boss(self):
		''' Boss enemy final challenge, comes out every 3rd screen '''
		if self.boss_spawned == True:
			return
		self.boss_spawned = True
		self.boss = FlyingBoss(position=(-100,730),parent=self,scale=0.6, speed=8)
		self.boss.boss_powerbar()
		self.boss.move_boss(self)
		
	def shoot_boss_laser(self):
		if self.solavou.destroyed==True:
			return 
		self.boss_laser=SpriteNode(Texture(ui. Image.named('images/IMG_0286.PNG')),scale=2,speed=1.5)
		
		self.boss_laser.position=self.boss.position
		self.add_child(self.boss_laser)
		sound.play_effect('game:Ding_1')
		self.boss_laser.run_action(Action.sequence([Action.move_by(0,-1000, 2), Action.remove()]))
		# Keep track of boss lasers for impact detection, should remove above happen.
		self.boss_lasers.append(self.boss_laser)
		
		
	
	def shoot_saucer_laser(self):
		''' Shoots laser bombs from whatever saucer is the 'zero'th saucer at a given time. Attempts to randomize met with index errors when suacer no longer exists
		'''
		if self.solavou.destroyed==True:
			return 
		self.saucer_laser=SpriteNode(Texture(ui.Image.named('spc:LaserBlue11')),scale=0.5,speed=1)
		self.saucer_laser.position=self.saucers[0].position
		self.add_child(self.saucer_laser)
#		sound.play_effect('digital:PhaserDown1')
		self.saucer_laser.run_action(Action.sequence([Action.move_by(0,-1000, 2), Action.remove()]))
		# Keep track of boss lasers for impact detection, should remove above happen.
		self.saucer_lasers.append(self.saucer_laser)
		
	
	def check_bomb_collisions(self):
		''' Calculate scene relative bomb and target position. Enemy only explode when bomb gets to the target (accurately)
		'''
		bomb_rel = self.sprite.point_from_scene(self.bomby.position)
		cross_rel = self.sprite.point_from_scene(self.bomb_target.position)
		for bomb in list(self.bombs):
			if not bomb.parent:
				self.bombs.remove(bomb)
				continue
			for index, turret_col in enumerate(self.turrets):
				if turret_col.frame.contains_point(cross_rel):
					if turret_col.frame.contains_point(bomb_rel):
						# Need to limit score die to re-looping 
						if self.turrets[index].parent:
							self.score += 60
						self.bomby.remove_from_parent
						self.turret_explosion(self.turrets[index].position)
						self.turrets[index].remove_from_parent()
	
	def check_laser_collisions(self):
		''' Method to monitor Solavou lasers to destroy saucers, etc, remove objects and lasers, make sounds.
		'''		
		for laser in list(self.lasers):
			# Remove lasers gone off screen
			if not laser.parent:
				self.lasers.remove(laser)
				continue
			for saucer in self.saucers:
				'''
				# if saucer is not saucer...
				if not isinstance(saucer, FlyingSaucer):
				print(',',end='')
				continue
				'''
				#...or its any destroyed object...
				if saucer.destroyed:
					self.saucers.remove(saucer)
					continue
				#... or saucer gone
				if not saucer.parent:
					self.saucers.remove(saucer)
					continue
				if saucer.frame.contains_point(laser.position):
					self.lasers.remove(laser)
					laser.remove_from_parent()
					self.destroy_saucer(saucer)
					self.saucers.remove(saucer)
					self.score+=30
					break
			
			if self.boss_spawned:
				if self.boss.frame.contains_point(laser.position):
					if self.lasers:
						self.lasers.remove(laser)
					laser.remove_from_parent()
					self.boss.take_damage(self,10)
				elif random.randint(0,1000)< 15:
					self.boss.repair_damage()
				# remove old boss lasers
				for boss_laser_ in list(self.boss_lasers):
					if not boss_laser_.parent:
						self.boss_lasers.remove(boss_laser_)
						
	def destroy_saucer(sender,saucer):
		sound.play_effect('arcade:Coin_2')
		saucer.destroyed=True
		saucer.remove_from_parent()
	
	def check_saucer_collisions(self):
		
		if self.solavou.destroyed == True:
			return
		# define a frame for player. note player is solavou and crosshairs
		player_hitbox = Rect(self.solavou.position.x - 15, self.solavou.position.y-15, 25, 25)
		
		# Check for overlap (collision)
		for saucer in list(self.saucers):
			if saucer.frame.intersects(player_hitbox):
				self.solavou_hit(self)
				self.saucers.remove(saucer)
				saucer.remove_from_parent()
		# Check for overlap with boss lasers
		for boss_laser in list(self.boss_lasers):
			if boss_laser.frame.intersects(player_hitbox):
				self.solavou_hit(self)
		for saucer_laser in list(self.saucer_lasers):
			if saucer_laser.frame.intersects(player_hitbox):
				self.solavou_hit(self)
				
	def solavou_hit(self,sender):
		'''
		New: if Solavou hits two aliens two lives taken at one time.
		'''
		self.solavou.destroyed=True
		sound.play_effect('arcade:Explosion_2',pitch=0.6)
		# Explosion sequence
		actions=[A.call(self.change_image),A.move_by(0,-5),A.call(self.change_image),A.move_by(0,-5),A.call(self.change_image),A.move_by(0,-5),A.call(self.change_image),A.move_by(0,-5),A.call(self.change_image),A.move_by(0,-5),A.call(self.change_image),A.move_by(0,-5),A.call(self.change_image),A.fade_to(0,2),A.wait(2),A.call(self.return_image)]
		self.solavou.run_action(Action.sequence(actions))
		#Actions run in near parallel time so this removes solavou before all explosion pics done.
		self.lives[self.solavou_lives-1].remove_from_parent()
		
		if self.solavou_lives:
			self.solavou_lives-=1
		else: #re-spawn player
			self.game_over_cleanup()
			
	# Image 355 is 7 explosion sequence in one png
	def change_image(self):
		''' built in pics work fine. subtext not working. Why?: The % must have low precedence or?
		'''
		self.solavou.texture= Texture(ui.Image.named('images/IMG_0355.PNG')).subtexture(((0.143*(self.explosion_index%7)),0,0.143,1))
		self.solavou.scale=4.2
		self.solavou.anchor_point=(0.55,0.35)
		self.explosion_index+=1
		
	# Put Solavou back after game over, TODO: not moveable until game starts
	def return_image(self):
		self.solavou.texture= Texture(ui.Image.named('images/IMG_0284.PNG'))
		self.solavou.position= (self.size.w/2,self.size.h/2-50)
		self.solavou.scale=1
		self.solavou.anchor_point=(0.5,0.02)
		self.solavou.speed=3.2
		self.solavou.alpha=1
		self.solavou.destroyed=False
		
	def turret_explosion(self,pos):
		''' Turret explosion '''
		# define an explosion sequence 
		turret_seq = [Action.scale_to(0.3,0.3),Action.scale_to(0.1,0.3),Action.fade_to(0,2)]
		self.turret_exp=SpriteNode('shp:Explosion00')
		self.turret_exp.position=pos
		self.turret_exp.scale=0.1
		self.sprite.add_child(self.turret_exp)
		self.turret_exp.run_action(Action.sequence(turret_seq))
		sound.play_effect('arcade:Explosion_2', pitch=1, volume=0.4)
		
	def shoot_laser(self):
		# limit 3 lasers at a Time
		if len(self.lasers) >= 3 or self.solavou.destroyed:
			return
		laser_temp=SpriteNode(Texture(ui. Image.named('images/IMG_0286.PNG')), parent= self)
		
		laser_temp.position= self.solavou.position+(0,15)
		actions = [Action.move_by(0, self.size.h, 1.2 * self.speed), Action.remove()]
		
		laser_temp.run_action(A.sequence(actions))
		
		self.lasers.append(laser_temp)
		sound.play_effect('digital:Laser4')
		
		
	def shoot_bomb(self):
		# limit 1 bomb at a Time
		if len(self.bombs) >= 1 or self.solavou.destroyed:
			return
		self.bomb_target.position= self.solavou.position+(0,195)
		self.add_child(self.bomb_target)
		
		target_action = [Action.move_by(0, -50, 0.5* self.speed), Action.remove()]
		self.bomb_target.run_action(Action.sequence(target_action))
		
		self.add_child(self.bomby)
		self.bomby.position= self.solavou.position+(0,25)
		
		actions = [Action.move_by(0, 120, 0.5* self.speed), Action.remove()]
		self.bomby.run_action(Action.sequence(actions))
		self.bombs.append(self.bomby)
		sound.play_effect('music/bomb.caf')
		
	def scroll_background(self):
		# Scroll main background in 4 slices mimicking endless world
		# todo: maybe pause for bosses
		
		self.scrolling=True
		seq=[Action.move_to(0,0,0),Action.move_by(0,-3850,20),Action.move_to(-444,0,0),Action.move_by(0,-3830,20),Action.move_to(820,0,0),Action.move_by(0,-3830,20),Action.call(self.spawn_boss),Action.move_to(445,0,0),Action.move_by(0,-3830,20),Action.
		move_to(0,0,0)]
		self.spawn_boss()
		self.sprite.run_action(Action.repeat_forever(Action.sequence(seq)))
	
	def start_over(self):
		''' items needed to make ready for next player to 'add coins and push 1 player' (i.e. not start new game though).
		'''
		self.solavou_lives = 2
		self.lives=[]
		self.restart_setup()
		self.started = True
		self.score = 0
		self.turret_reset()
		# Restart Background from start of map
		self.scroll_background()
		
	def game_over_cleanup(self):
		self.allow_touch = False
		self.end_label = LabelNode('Game Over',position=(self.size.w/2,self. size.h/2-300),font=('Marker Felt',34))
		self.add_child(self.end_label)
		self.game_over = True
		self.started = False
		self.xevious.run_action(Action.sequence( [Action.wait(1), Action.fade_to(1.0,3)]))
		
		self.insertcoins.run_action(Action.fade_to(1,3))
		self.namco.run_action(Action.fade_to(1,3))
		self.pright.run_action(Action.fade_to(1,3))
		
		# Update highscore
		if self.score > self.highscore_val:
			with open('.XeviousHighscore', 'w') as f:
				f.write(str(self.score))
			self.highscore_node.text = str(self.score)
			self.highscore_val=self.score
		# Kill background music
		sound.stop_all_effects()
		self.xevious.run_action(A.sequence([A.call(play_congrat),A.wait(1.5),A.call(play_you_lose),A.wait(1.5),A.call(self.resume_touches)]))
		# End Main Scene 
		
def play_congrat():
	''' End game sound effect vocals not in original game, followed by...'''
	sound.play_effect('voice:female_congratulations')
def play_you_lose():
	''' You lose vocals after Cograts'''
	sound.play_effect('voice:female_you_lose')
	
def play_norm():
	'''Irritating background music'''
	sound.play_effect('music/normPlay.caf')
	
	
if __name__ == '__main__':
	console.clear()
	run(MyScene(), PORTRAIT, show_fps=True)


