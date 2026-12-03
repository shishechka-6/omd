import json
import keyword


def convert(value):
    """Преобразует словари и списки в объекты"""
    if isinstance(value, dict):
        return JsonObject(value)
    if isinstance(value, list):
        return [convert(item) for item in value]
    return value


class JsonObject:
    """Словарь с доступом через точку"""

    def __init__(self, mapping):
        for key, value in mapping.items():
            if keyword.iskeyword(key):
                key += '_'
            setattr(self, key, convert(value))


class Advert(JsonObject):
    """Объявление с проверкой title и цены"""

    def __init__(self, mapping):
        if 'title' not in mapping:
            raise ValueError('title is required')
        other_fields = dict(mapping)
        price = other_fields.pop('price', 0)
        super().__init__(other_fields)
        self.price = price

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError('price must be >= 0')
        self._price = value

    def __str__(self):
        return f'{self.title} | {self.price} ₽'


class ColorizeMixin:
    """Добавляет цвет к __str__"""

    def __str__(self):
        text = super().__str__()
        return f'\x1b[{self.repr_color_code}m{text}\x1b[0m'


# super().__str__() в миксине вызывает Advert.__str__,
# потому что в MRO ColoredAdvert после ColorizeMixin идет Advert
class ColoredAdvert(ColorizeMixin, Advert):
    repr_color_code = 33


class Note:
    def __init__(self, text):
        self.text = text

    def __str__(self):
        return self.text


class ColoredNote(ColorizeMixin, Note):
    repr_color_code = 32


if __name__ == '__main__':
    listing = json.loads('''{
        "title": "Вельш-корги",
        "price": 1000,
        "class": "dogs",
        "location": {"address": "Тишково"},
        "photos": [{"url": "https://example.com/corgi.jpg"}]
    }''')
    ad = Advert(listing)
    assert ad.location.address == 'Тишково'
    assert ad.photos[0].url == 'https://example.com/corgi.jpg'
    assert ad.class_ == 'dogs'

    free_ad = Advert({'title': 'Учебник'})
    assert free_ad.price == 0
    free_ad.price = 200
    assert free_ad.price == 200

    assert str(ad) == 'Вельш-корги | 1000 ₽'
    assert str(free_ad) == 'Учебник | 200 ₽'
    assert str(ColoredAdvert(listing)) == '\x1b[33mВельш-корги | 1000 ₽\x1b[0m'
    assert str(ColoredNote('Готово')) == '\x1b[32mГотово\x1b[0m'

    try:
        Advert({'price': 100})
        assert False, 'нет ошибки без title'
    except ValueError:
        pass

    try:
        Advert({'title': 'Шкаф', 'price': -1})
        assert False, 'нет ошибки при отрицательной цене'
    except ValueError:
        pass

    try:
        free_ad.price = -5
        assert False, 'нет ошибки при присваивании отрицательной цены'
    except ValueError:
        pass
    assert free_ad.price == 200

    print(ColoredAdvert(listing))
    print(ColoredNote('Все проверки пройдены'))
