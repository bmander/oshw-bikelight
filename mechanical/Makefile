# solventc v0.1.42 or later: https://github.com/bmander/geomsolver/releases
SOLVENTC ?= solventc
RUN = $(SOLVENTC) --no-progress
CASES := compact standard longrun
PARTS := body cap gasket sled
SHARED := bezel boot plug upper lower
BARS := 25.4 22.2
SRC := $(wildcard bikelight/*.sv)

all: check export

# Every claim of every case, and the swept ones: a claim refuted or undecided, or a freedom left
# in the drawing, fails.
check:
	@SOLVENTC="$(SOLVENTC)" sh ./check.sh

export: $(CASES:%=export/%.step) export/shared/heat_plate.step \
  $(BARS:%=export/shared/upper_%.stl)

export/%.step: %.sv $(SRC)
	@mkdir -p export/$*
	$(RUN) --no-check $< --tolerance 0.01mm \
	  $(foreach p,$(PARTS),--stl export/$*/$(p).stl --solid light.$(p).body) > /dev/null
	$(RUN) --no-check $< --step-assembly $@ > /dev/null

export/shared/heat_plate.step: compact.sv $(SRC)
	@mkdir -p $(@D)
	$(RUN) --no-check $< --tolerance 0.01mm \
	  $(foreach p,$(SHARED),--stl $(@D)/$(p).stl --solid light.$(p).body) \
	  --step $@ --solid light.plate.body > /dev/null

export/shared/upper_%.stl: compact.sv $(SRC)
	@mkdir -p $(@D)
	$(RUN) --no-check --set bar_d=$*mm $< --tolerance 0.01mm \
	  --stl $@ --solid light.upper.body --stl $(@D)/lower_$*.stl --solid light.lower.body > /dev/null

# Pictures: each case whole and cut, each printed part of each case, and the shared parts once.
renders: $(CASES:%=renders/%_front.png) renders/parts/bezel_front.png

renders/%_front.png: %.sv $(SRC)
	@mkdir -p renders/$*
	$(RUN) --no-check $< \
	  --png $@ --view -35,20 --size 1200 --hide light.cable \
	  --png renders/$*_rear.png --view 130,25 --size 1200 --hide light.cable \
	  --png renders/$*_below.png --view -35,-25 --size 1200 --hide light.cable,light.bar,light.upper,light.lower \
	  --png renders/$*_section_side.png --view right --section x=0mm --size 1400 --hide light.bar,light.cable \
	  --png renders/$*_section_usb.png --view front --section y=61mm --size 1200 --hide light.bar,light.upper,light.lower,light.plug \
	  --png renders/$*/body.png --solid light.body.body --view 130,25 --size 1000 \
	  --png renders/$*/cap.png --solid light.cap.body --view -60,25 --size 1000 \
	  --png renders/$*/sled.png --solid light.sled.body --view 130,25 --size 1000 \
	  --png renders/$*/gasket.png --solid light.gasket.body --view -60,25 --size 1000 > /dev/null

renders/parts/bezel_front.png: compact.sv $(SRC)
	@mkdir -p $(@D)
	$(RUN) --no-check $< \
	  --png $@ --solid light.bezel.body --view -35,20 --size 1000 \
	  --png $(@D)/bezel_back.png --solid light.bezel.body --view 145,20 --size 1000 \
	  --png $(@D)/heat_plate.png --solid light.plate.body --view -35,20 --size 1000 \
	  --png $(@D)/boot.png --solid light.boot.body --view -35,25 --size 800 \
	  --png $(@D)/usb_plug.png --solid light.plug.body --view -120,25 --size 800 \
	  --png $(@D)/clamp_upper.png --solid light.upper.body --view 40,25 --size 1000 \
	  --png $(@D)/clamp_lower.png --solid light.lower.body --view 40,-35 --size 1000 > /dev/null

.PHONY: all check export renders
