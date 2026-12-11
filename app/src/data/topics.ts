import anmeldung from '../../feed-sample/v1/topics/anmeldung.json';
import apotheke from '../../feed-sample/v1/topics/apotheke.json';
import bahn from '../../feed-sample/v1/topics/bahn.json';
import type { Topic } from '../reader/model';
export const topics: Topic[] = [anmeldung, apotheke, bahn];
