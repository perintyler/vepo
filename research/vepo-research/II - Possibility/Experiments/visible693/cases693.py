from stage693 import instance
from image_certificate import lower, exclusions
p,d=instance()
print('exclusions',exclusions(p))
print('lower',lower(p,d))
